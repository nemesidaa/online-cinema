package handlers

import (
	database "cinema-back/internal/db"
	"cinema-back/internal/model"
	"encoding/json"
	"net/http"
	"time"

	"github.com/gin-gonic/gin"
)

type OrderRequest struct {
	Items []struct {
		ProductType string `json:"product_type"`
		ItemID      uint   `json:"item_id"`
		Quantity    int    `json:"quantity"`
	} `json:"items" binding:"required"`
}

func CreateOrder(c *gin.Context) {
	userID := c.GetUint("userID")
	var req OrderRequest
	if err := c.ShouldBindJSON(&req); err != nil {
		c.JSON(http.StatusBadRequest, gin.H{"error": err.Error()})
		return
	}

	var total float64
	var orderItems []model.OrderItem

	for _, it := range req.Items {
		var itemName string
		var price float64
		if it.ProductType == "ticket" {
			var movie model.Movie
			if err := database.DB.First(&movie, it.ItemID).Error; err != nil {
				c.JSON(http.StatusBadRequest, gin.H{"error": "movie not found"})
				return
			}
			itemName = "Билет на фильм: " + movie.Title
			price = 350.0
		} else {
			var product model.Product
			if err := database.DB.First(&product, it.ItemID).Error; err != nil {
				c.JSON(http.StatusBadRequest, gin.H{"error": "product not found"})
				return
			}
			itemName = product.Name
			price = product.Price
		}
		orderItems = append(orderItems, model.OrderItem{
			ProductType: it.ProductType,
			ItemID:      it.ItemID,
			ItemName:    itemName,
			Price:       price,
			Quantity:    it.Quantity,
		})
		total += price * float64(it.Quantity)
	}

	// Генерация QR-данных (имитация)
	qrData := map[string]interface{}{
		"order_total": total,
		"user_id":     userID,
		"timestamp":   time.Now(),
	}
	qrJSON, _ := json.Marshal(qrData)

	order := model.Order{
		UserID:        userID,
		Total:         total,
		Status:        "pending",
		PaymentQRData: string(qrJSON),
	}
	if err := database.DB.Create(&order).Error; err != nil {
		c.JSON(http.StatusInternalServerError, gin.H{"error": "failed to create order"})
		return
	}

	for i := range orderItems {
		orderItems[i].OrderID = order.ID
	}
	if err := database.DB.Create(&orderItems).Error; err != nil {
		c.JSON(http.StatusInternalServerError, gin.H{"error": "failed to create order items"})
		return
	}

	// Очищаем корзину после создания заказа
	database.DB.Where("user_id = ?", userID).Delete(&model.CartItem{})

	c.JSON(http.StatusCreated, gin.H{
		"order_id": order.ID,
		"total":    total,
		"qr_data":  qrJSON,
	})
}

func ConfirmPayment(c *gin.Context) {
	var req struct {
		OrderID uint `json:"order_id" binding:"required"`
	}
	if err := c.ShouldBindJSON(&req); err != nil {
		c.JSON(http.StatusBadRequest, gin.H{"error": err.Error()})
		return
	}
	var order model.Order
	if err := database.DB.First(&order, req.OrderID).Error; err != nil {
		c.JSON(http.StatusNotFound, gin.H{"error": "order not found"})
		return
	}
	now := time.Now()
	order.Status = "paid"
	order.PaymentConfirmedAt = &now
	database.DB.Save(&order)
	c.JSON(http.StatusOK, gin.H{"message": "payment confirmed"})
}
