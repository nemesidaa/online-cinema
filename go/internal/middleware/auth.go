package middleware

import (
	"cinema-back/internal/utils"
	"net/http"
	"strings"

	"github.com/gin-gonic/gin"
)

const accessCookieName = "access_token"

func AuthMiddleware() gin.HandlerFunc {
	return func(c *gin.Context) {
		var tokenString string

		if accessEnc, err := c.Cookie(accessCookieName); err == nil && accessEnc != "" {
			tokenString = accessEnc
			claims, err := utils.DecryptAndValidateAccess(accessEnc)
			if err == nil {
				c.Set("userID", claims.UserID)
				c.Set("role", claims.Role)
				c.Next()
				return
			}
		}

		authHeader := c.GetHeader("Authorization")
		if authHeader != "" {
			parts := strings.Split(authHeader, " ")
			if len(parts) == 2 && parts[0] == "Bearer" {
				claims, err := utils.ValidateAccessToken(parts[1])
				if err == nil {
					c.Set("userID", claims.UserID)
					c.Set("role", claims.Role)
					c.Next()
					return
				}
			}
		}

		_ = tokenString
		c.AbortWithStatusJSON(http.StatusUnauthorized, gin.H{"error": "unauthorized"})
	}
}

func AdminMiddleware() gin.HandlerFunc {
	return func(c *gin.Context) {
		role, exists := c.Get("role")
		if !exists || role != "admin" {
			c.AbortWithStatusJSON(http.StatusForbidden, gin.H{"error": "admin access required"})
			return
		}
		c.Next()
	}
}
