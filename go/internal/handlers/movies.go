package handlers

import (
	database "cinema-back/internal/db"
	"cinema-back/internal/model"
	"net/http"
	"strconv"

	"github.com/gin-gonic/gin"
)

func GetMovies(c *gin.Context) {
	search := c.Query("search")
	genre := c.Query("genre")
	year := c.Query("year")

	query := database.DB.Model(&model.Movie{}).Preload("Genres")
	if search != "" {
		query = query.Where("title ILIKE ?", "%"+search+"%")
	}
	if genre != "" {
		query = query.Joins("JOIN movie_genres ON movie_genres.movie_id = movies.id").
			Joins("JOIN genres ON genres.id = movie_genres.genre_id").
			Where("genres.name = ?", genre)
	}
	if year != "" {
		query = query.Where("release_year = ?", year)
	}

	var movies []model.Movie
	if err := query.Find(&movies).Error; err != nil {
		c.JSON(http.StatusInternalServerError, gin.H{"error": "failed to fetch movies"})
		return
	}
	c.JSON(http.StatusOK, movies)
}

func GetMovieByID(c *gin.Context) {
	id, err := strconv.ParseUint(c.Param("id"), 10, 32)
	if err != nil {
		c.JSON(http.StatusBadRequest, gin.H{"error": "invalid movie id"})
		return
	}
	var movie model.Movie
	if err := database.DB.Preload("Genres").Preload("Persons").First(&movie, id).Error; err != nil {
		c.JSON(http.StatusNotFound, gin.H{"error": "movie not found"})
		return
	}
	c.JSON(http.StatusOK, movie)
}

func AddToFavorites(c *gin.Context) {
	userID := c.GetUint("userID")
	movieID, err := strconv.ParseUint(c.Param("id"), 10, 32)
	if err != nil {
		c.JSON(http.StatusBadRequest, gin.H{"error": "invalid movie id"})
		return
	}
	fav := model.Favorite{
		UserID:  userID,
		MovieID: uint(movieID),
	}
	if err := database.DB.Create(&fav).Error; err != nil {
		c.JSON(http.StatusInternalServerError, gin.H{"error": "failed to add to favorites"})
		return
	}
	c.JSON(http.StatusCreated, gin.H{"message": "added to favorites"})
}

func GetFavorites(c *gin.Context) {
	userID := c.GetUint("userID")
	var favorites []model.Favorite
	if err := database.DB.Where("user_id = ?", userID).Preload("Movie").Find(&favorites).Error; err != nil {
		c.JSON(http.StatusInternalServerError, gin.H{"error": "failed to fetch favorites"})
		return
	}
	// movies := make([]model.Movie, len(favorites))
	// for i, fav := range favorites {
	// movies[i] = fav.MovieID // TODO
	// }
	c.JSON(http.StatusOK, favorites)
}
