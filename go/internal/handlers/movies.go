package handlers

import (
	database "cinema-back/internal/db"
	"cinema-back/internal/model"
	"cinema-back/internal/utils"
	"net/http"
	"strconv"

	"github.com/gin-gonic/gin"
	"gorm.io/gorm"
)

type MovieWithReviewCount struct {
	model.Movie
	ReviewCount int64 `json:"review_count" gorm:"->;column:review_count"`
}

func applyMovieFilters(query *gorm.DB, search, genre, year string) *gorm.DB {
	if search != "" {
		query = query.Where("movies.title ILIKE ?", "%"+search+"%")
	}
	if genre != "" {
		query = query.Joins("JOIN movie_genres ON movie_genres.movie_id = movies.id").
			Joins("JOIN genres ON genres.id = movie_genres.genre_id").
			Where("genres.name = ?", genre)
	}
	if year != "" {
		query = query.Where("movies.release_year = ?", year)
	}
	return query
}

func GetMovies(c *gin.Context) {
	search := c.Query("search")
	genre := c.Query("genre")
	year := c.Query("year")
	page, limit, offset := utils.ParsePagination(c)

	countQuery := applyMovieFilters(database.DB.Model(&model.Movie{}), search, genre, year)
	var total int64
	if err := countQuery.Count(&total).Error; err != nil {
		c.JSON(http.StatusInternalServerError, gin.H{"error": "failed to count movies"})
		return
	}

	query := applyMovieFilters(
		database.DB.
			Select("movies.*, (SELECT COUNT(*) FROM reviews WHERE reviews.movie_id = movies.id) AS review_count").
			Table("movies"),
		search, genre, year,
	)

	var movies []MovieWithReviewCount
	if err := query.Offset(offset).Limit(limit).Find(&movies).Error; err != nil {
		c.JSON(http.StatusInternalServerError, gin.H{"error": "failed to fetch movies"})
		return
	}

	if len(movies) > 0 {
		var movieIDs []uint
		for _, m := range movies {
			movieIDs = append(movieIDs, m.ID)
		}

		var fullMovies []model.Movie
		database.DB.Where("id IN ?", movieIDs).Preload("Genres").Find(&fullMovies)

		genreMap := make(map[uint][]model.Genre)
		for _, fm := range fullMovies {
			genreMap[fm.ID] = fm.Genres
		}

		for i := range movies {
			movies[i].Movie.Genres = genreMap[movies[i].ID]
		}
	}

	c.JSON(http.StatusOK, utils.PaginatedResponse{
		Items: movies,
		Total: total,
		Page:  page,
		Limit: limit,
	})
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
	c.JSON(http.StatusOK, favorites)
}
