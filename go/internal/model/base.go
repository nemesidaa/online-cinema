package model

import (
	"time"

	_ "gorm.io/gorm"
)

type User struct {
	ID           uint      `gorm:"primaryKey" json:"id"`
	Email        string    `gorm:"unique;not null" json:"email"`
	PasswordHash string    `gorm:"not null" json:"-"`
	Role         string    `gorm:"default:'user'" json:"role"`
	IsBlocked    bool      `gorm:"default:false" json:"is_blocked"`
	CreatedAt    time.Time `json:"created_at"`
}

type Genre struct {
	ID   uint   `gorm:"primaryKey" json:"id"`
	Name string `gorm:"unique;not null" json:"name"`
}

type Person struct {
	ID   uint   `gorm:"primaryKey" json:"id"`
	Name string `gorm:"not null" json:"name"`
	Role string `gorm:"not null" json:"role"` // 'actor' or 'director'
}

type Movie struct {
	ID          uint      `gorm:"primaryKey" json:"id"`
	Title       string    `gorm:"not null" json:"title"`
	Description string    `json:"description"`
	ReleaseYear int       `json:"release_year"`
	Rating      float64   `gorm:"default:0" json:"rating"`
	PosterURL   string    `json:"poster_url"`
	TrailerURL  string    `json:"trailer_url"`
	VideoURL    string    `gorm:"not null" json:"video_url"`
	CreatedAt   time.Time `json:"created_at"`
	Genres      []Genre   `gorm:"many2many:movie_genres" json:"genres,omitempty"`
	Persons     []Person  `gorm:"many2many:movie_persons" json:"persons,omitempty"`
}

type MovieGenre struct {
	MovieID uint `gorm:"primaryKey"`
	GenreID uint `gorm:"primaryKey"`
}

type MoviePerson struct {
	MovieID  uint `gorm:"primaryKey"`
	PersonID uint `gorm:"primaryKey"`
}

type Review struct {
	ID        uint      `gorm:"primaryKey" json:"id"`
	UserID    uint      `json:"user_id"`
	MovieID   uint      `json:"movie_id"`
	Rating    int       `json:"rating" gorm:"check:rating >= 1 AND rating <= 5"`
	Comment   string    `json:"desc" gorm:"column:comment"`
	CreatedAt time.Time `json:"created_at"`
	User      User      `gorm:"foreignKey:UserID" json:"user,omitempty"`
}

type Favorite struct {
	UserID  uint      `gorm:"primaryKey" json:"user_id"`
	MovieID uint      `gorm:"primaryKey" json:"movie_id"`
	AddedAt time.Time `json:"added_at"`
	Movie   Movie     `gorm:"foreignKey:MovieID" json:"movie,omitempty"`
}

type WatchHistory struct {
	ID              uint      `gorm:"primaryKey" json:"id"`
	UserID          uint      `json:"user_id"`
	MovieID         uint      `json:"movie_id"`
	ProgressSeconds int       `json:"progress_seconds"`
	LastWatch       time.Time `json:"last_watch"`
}

type Product struct {
	ID          uint      `gorm:"primaryKey" json:"id"`
	Name        string    `gorm:"not null" json:"name"`
	Category    string    `gorm:"not null" json:"category"`
	Price       float64   `json:"price"`
	ImageURL    string    `json:"image_url"`
	IsAvailable bool      `gorm:"default:true" json:"is_available"`
	CreatedAt   time.Time `json:"created_at"`
}

type CartItem struct {
	ID          uint      `gorm:"primaryKey" json:"id"`
	UserID      uint      `json:"user_id"`
	ProductType string    `json:"product_type"` // "ticket" or "product"
	ItemID      uint      `json:"item_id"`      // movie_id or product_id
	Quantity    int       `json:"quantity"`
	AddedAt     time.Time `json:"added_at"`
}

type Order struct {
	ID                 uint        `gorm:"primaryKey" json:"id"`
	UserID             uint        `json:"user_id"`
	OrderDate          time.Time   `json:"order_date"`
	Total              float64     `json:"total"`
	Status             string      `gorm:"default:'pending'" json:"status"` // pending, paid, cancelled
	PaymentQRData      string      `json:"payment_qr_data"`
	PaymentConfirmedAt *time.Time  `json:"payment_confirmed_at"`
	Items              []OrderItem `gorm:"foreignKey:OrderID" json:"items"`
}

type OrderItem struct {
	ID          uint    `gorm:"primaryKey" json:"id"`
	OrderID     uint    `json:"order_id"`
	ProductType string  `json:"product_type"` // "ticket", "product"
	ItemID      uint    `json:"item_id"`
	ItemName    string  `json:"item_name"`
	Price       float64 `json:"price"`
	Quantity    int     `json:"quantity"`
}
