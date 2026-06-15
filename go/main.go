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

	// CORS — credentials требуют явных origins
	r.Use(cors.New(cors.Config{
		AllowOrigins:     []string{"http://localhost:5173", "https://localhost:6173", "https://localhost", "http://localhost"},
		AllowMethods:     []string{"GET", "POST", "PUT", "PATCH", "DELETE", "OPTIONS"},
		AllowHeaders:     []string{"Origin", "Content-Type", "Authorization"},
		ExposeHeaders:    []string{"Content-Length"},
		AllowCredentials: true,
	}))

	api := r.Group("/api")
	{
		// Публичные маршруты
		api.POST("/register", handlers.Register)
		api.POST("/login", handlers.Login)
		api.PATCH("/access", handlers.RefreshAccess)
		api.POST("/logout", handlers.Logout)
		api.GET("/movies", handlers.GetMovies)
		api.GET("/movies/:id", handlers.GetMovieByID)
		api.GET("/movies/:id/reviews", handlers.GetMovieReviews)
		api.GET("/products", handlers.GetProducts)

		// Защищённые маршруты
		auth := api.Group("/")
		auth.Use(middleware.AuthMiddleware())
		{
			auth.GET("/profile", handlers.GetProfile)
			auth.POST("/favorites/:id", handlers.AddToFavorites)
			auth.GET("/favorites", handlers.GetFavorites)
			auth.POST("/movies/:id/reviews", handlers.CreateOrUpdateReview)

			auth.POST("/cart", handlers.AddToCart)
			auth.GET("/cart", handlers.GetCart)
			auth.DELETE("/cart", handlers.ClearCart)

			auth.POST("/orders", handlers.CreateOrder)
			auth.POST("/orders/pay", handlers.ConfirmPayment)
		}
	}

	r.Run(":" + config.AppConfig.Port)
}
