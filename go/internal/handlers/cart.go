package handlers

import (
	database "cinema-back/internal/db"
	"cinema-back/internal/model"
	"net/http"

	"github.com/gin-gonic/gin"
)

type AddToCartRequest struct {
	ProductType string `json:"product_type" binding:"required,oneof=ticket product"`
	ItemID      uint   `json:"item_id" binding:"required"`
	Quantity    int    `json:"quantity" binding:"required,min=1"`
}

func AddToCart(c *gin.Context) {
	userID := c.GetUint("userID")
	var req AddToCartRequest
	if err := c.ShouldBindJSON(&req); err != nil {
		c.JSON(http.StatusBadRequest, gin.H{"error": err.Error()})
		return
	}
	// Проверка существования товара
	if req.ProductType == "ticket" {
		var movie model.Movie
		if err := database.DB.First(&movie, req.ItemID).Error; err != nil {
			c.
				JSON(http.StatusNotFound, gin.H{"error": "movie not found"})
			return
		}
	} else {
		var product model.Product
		if err := database.DB.First(&product, req.ItemID).Error; err != nil {
			c.JSON(http.StatusNotFound, gin.H{"error": "product not found"})
			return
		}
	}
	// Если уже есть в корзине, обновляем количество
	var existing model.CartItem
	err := database.DB.Where("user_id = ? AND product_type = ? AND item_id = ?", userID, req.ProductType, req.ItemID).First(&existing).Error
	if err == nil {
		existing.Quantity += req.Quantity
		database.DB.Save(&existing)
		c.JSON(http.StatusOK, gin.H{"message": "cart updated"})
		return
	}
	cartItem := model.CartItem{
		UserID:      userID,
		ProductType: req.ProductType,
		ItemID:      req.ItemID,
		Quantity:    req.Quantity,
	}
	if err := database.DB.Create(&cartItem).Error; err != nil {
		c.JSON(http.StatusInternalServerError, gin.H{"error": "failed to add to cart"})
		return
	}
	c.JSON(http.StatusCreated, gin.H{"message": "added to cart"})
}

func GetCart(c *gin.Context) {
	userID := c.GetUint("userID")
	var items []model.CartItem
	if err := database.DB.Where("user_id = ?", userID).Find(&items).Error; err != nil {
		c.JSON(http.StatusInternalServerError, gin.H{"error": "failed to fetch cart"})
		return
	}
	// Обогащаем данными о продуктах/фильмах
	type CartItemResponse struct {
		ID          uint    `json:"id"`
		ProductType string  `json:"product_type"`
		ItemID      uint    `json:"item_id"`
		Name        string  `json:"name"`
		Price       float64 `json:"price"`
		Quantity    int     `json:"quantity"`
	}
	var response []CartItemResponse
	for _, item := range items {
		var name string
		var price float64
		if item.ProductType == "ticket" {
			var movie model.Movie
			database.DB.First(&movie, item.ItemID)
			name = "Билет на фильм: " + movie.Title
			price = 350.0 // можно хранить цену билета в отдельной таблице
		} else {
			var product model.Product
			database.DB.First(&product, item.ItemID)
			name = product.Name
			price = product.Price
		}
		response = append(response, CartItemResponse{
			ID:          item.ID,
			ProductType: item.ProductType,
			ItemID:      item.ItemID,
			Name:        name,
			Price:       price,
			Quantity:    item.Quantity,
		})
	}
	c.JSON(http.StatusOK, response)
}

func ClearCart(c *gin.Context) {
	userID := c.GetUint("userID")
	database.DB.Where("user_id = ?", userID).Delete(&model.CartItem{})
	c.JSON(http.StatusOK, gin.H{"message": "cart cleared"})
}
