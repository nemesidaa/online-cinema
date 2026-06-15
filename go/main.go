package main

import (
	"cinema-back/internal/config"
	database "cinema-back/internal/db"
	"cinema-back/internal/handlers"
	"cinema-back/internal/middleware"

	"github.com/gin-contrib/cors"
	"github.com/gin-gonic/gin"
)

func main() {
	config.LoadConfig()
	database.Connect()

	r := gin.Default()

	// CORS для взаимодействия с PyQt6 клиентом
	r.Use(cors.New(cors.Config{
		AllowOrigins:     []string{"*"},
		AllowMethods:     []string{"GET", "POST", "PUT", "DELETE", "OPTIONS"},
		AllowHeaders:     []string{"Origin", "Content-Type", "Authorization"},
		ExposeHeaders:    []string{"Content-Length"},
		AllowCredentials: true,
	}))

	api := r.Group("/api")
	{
		// Публичные маршруты
		api.POST("/register", handlers.Register)
		api.POST("/login", handlers.Login)
		api.GET("/movies", handlers.GetMovies)
		api.GET("/movies/:id", handlers.GetMovieByID)
		api.GET("/products", handlers.GetProducts)

		// Защищённые маршруты
		auth := api.Group("/")
		auth.Use(middleware.AuthMiddleware())
		{
			auth.GET("/profile", handlers.GetProfile)
			auth.POST("/favorites/:id", handlers.AddToFavorites)
			auth.GET("/favorites", handlers.GetFavorites)

			auth.POST("/cart", handlers.AddToCart)
			auth.GET("/cart", handlers.GetCart)
			auth.DELETE("/cart", handlers.ClearCart)

			auth.POST("/orders", handlers.CreateOrder)
			auth.POST("/orders/pay", handlers.ConfirmPayment)
		}
	}

	r.Run(":" + config.AppConfig.Port)
}
