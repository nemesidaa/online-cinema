package utils

import (
	"cinema-back/internal/config"
	"errors"
	"time"

	"github.com/golang-jwt/jwt/v5"
)

type Claims struct {
	UserID uint   `json:"user_id"`
	Role   string `json:"role"`
	Type   string `json:"type"` // "access" or "refresh"
	jwt.RegisteredClaims
}

const (
	TokenTypeAccess  = "access"
	TokenTypeRefresh = "refresh"
)

func GenerateAccessToken(userID uint, role string) (string, error) {
	return generateToken(userID, role, TokenTypeAccess, 2*time.Minute)
}

func GenerateRefreshToken(userID uint, role string) (string, error) {
	return generateToken(userID, role, TokenTypeRefresh, 24*time.Hour)
}

func generateToken(userID uint, role, tokenType string, ttl time.Duration) (string, error) {
	claims := Claims{
		UserID: userID,
		Role:   role,
		Type:   tokenType,
		RegisteredClaims: jwt.RegisteredClaims{
			ExpiresAt: jwt.NewNumericDate(time.Now().Add(ttl)),
			IssuedAt:  jwt.NewNumericDate(time.Now()),
		},
	}
	token := jwt.NewWithClaims(jwt.SigningMethodHS256, claims)
	return token.SignedString([]byte(config.AppConfig.JWTSecret))
}

func ValidateToken(tokenString string) (*Claims, error) {
	return validateTokenOfType(tokenString, "")
}

func ValidateAccessToken(tokenString string) (*Claims, error) {
	return validateTokenOfType(tokenString, TokenTypeAccess)
}

func ValidateRefreshToken(tokenString string) (*Claims, error) {
	return validateTokenOfType(tokenString, TokenTypeRefresh)
}

func validateTokenOfType(tokenString, expectedType string) (*Claims, error) {
	token, err := jwt.ParseWithClaims(tokenString, &Claims{}, func(token *jwt.Token) (interface{}, error) {
		return []byte(config.AppConfig.JWTSecret), nil
	})
	if err != nil {
		return nil, err
	}
	claims, ok := token.Claims.(*Claims)
	if !ok || !token.Valid {
		return nil, errors.New("invalid token")
	}
	if expectedType != "" && claims.Type != expectedType {
		return nil, errors.New("invalid token type")
	}
	return claims, nil
}

func GenerateEncryptedAccessToken(userID uint, role string) (string, error) {
	jwtToken, err := GenerateAccessToken(userID, role)
	if err != nil {
		return "", err
	}
	return XEncrypt(jwtToken, CipherKey()), nil
}

func GenerateEncryptedRefreshToken(userID uint, role string) (string, error) {
	jwtToken, err := GenerateRefreshToken(userID, role)
	if err != nil {
		return "", err
	}
	return XEncrypt(jwtToken, CipherKey()), nil
}

func DecryptAndValidateAccess(encrypted string) (*Claims, error) {
	jwtToken, err := XDecrypt(encrypted, CipherKey())
	if err != nil {
		return nil, err
	}
	return ValidateAccessToken(jwtToken)
}

func DecryptAndValidateRefresh(encrypted string) (*Claims, error) {
	jwtToken, err := XDecrypt(encrypted, CipherKey())
	if err != nil {
		return nil, err
	}
	return ValidateRefreshToken(jwtToken)
}

// GenerateToken сохранён для обратной совместимости.
func GenerateToken(userID uint, role string) (string, error) {
	return GenerateAccessToken(userID, role)
}
