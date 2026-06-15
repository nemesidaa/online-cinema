package handlers

import (
	"cinema-back/internal/utils"
	"net/http"

	"github.com/gin-gonic/gin"
)

const (
	accessCookieName  = "access_token"
	refreshCookieName = "refresh_token"
)

func setAuthCookies(c *gin.Context, userID uint, role string) error {
	access, err := utils.GenerateEncryptedAccessToken(userID, role)
	if err != nil {
		return err
	}
	refresh, err := utils.GenerateEncryptedRefreshToken(userID, role)
	if err != nil {
		return err
	}

	secure := c.Request.TLS != nil || c.GetHeader("X-Forwarded-Proto") == "https"

	c.SetSameSite(http.SameSiteLaxMode)
	c.SetCookie(accessCookieName, access, 120, "/", "", secure, true)
	c.SetCookie(refreshCookieName, refresh, 86400, "/", "", secure, true)
	return nil
}

func clearAuthCookies(c *gin.Context) {
	secure := c.Request.TLS != nil || c.GetHeader("X-Forwarded-Proto") == "https"
	c.SetSameSite(http.SameSiteLaxMode)
	c.SetCookie(accessCookieName, "", -1, "/", "", secure, true)
	c.SetCookie(refreshCookieName, "", -1, "/", "", secure, true)
}
