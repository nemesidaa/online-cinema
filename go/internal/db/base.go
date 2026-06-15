package database

import (
	"cinema-back/internal/config"
	"cinema-back/internal/model"
	"log"

	"gorm.io/driver/postgres"
	"gorm.io/gorm"
)

var DB *gorm.DB

func Connect() {
	dsn := "host=" + config.AppConfig.DBHost +
		" user=" + config.AppConfig.DBUser +
		" password=" + config.AppConfig.DBPassword +
		" dbname=" + config.AppConfig.DBName +
		" port=" + config.AppConfig.DBPort +
		" sslmode=disable TimeZone=UTC"

	var err error
	DB, err = gorm.Open(postgres.Open(dsn), &gorm.Config{})
	if err != nil {
		log.Fatal("Failed to connect to database: ", err)
	}

	// Автомиграция (создание таблиц)
	DB.AutoMigrate(
		&model.User{},
		&model.Genre{},
		&model.Person{},
		&model.Movie{},
		&model.MovieGenre{},
		&model.MoviePerson{},
		&model.Review{},
		&model.Favorite{},
		&model.WatchHistory{},
		&model.Product{},
		&model.CartItem{},
		&model.Order{},
		&model.OrderItem{},
	)
}
