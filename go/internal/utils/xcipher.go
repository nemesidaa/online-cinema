package utils

import (
	"cinema-back/internal/config"
	"encoding/base64"
	"errors"
)

// XCipher — быстрый XOR-шифр поверх JWT (X > JWT).
func XEncrypt(plain string, key []byte) string {
	data := []byte(plain)
	out := make([]byte, len(data))
	for i, b := range data {
		out[i] = b ^ key[i%len(key)]
	}
	return base64.URLEncoding.EncodeToString(out)
}

func XDecrypt(encoded string, key []byte) (string, error) {
	data, err := base64.URLEncoding.DecodeString(encoded)
	if err != nil {
		return "", err
	}
	if len(key) == 0 {
		return "", errors.New("empty cipher key")
	}
	out := make([]byte, len(data))
	for i, b := range data {
		out[i] = b ^ key[i%len(key)]
	}
	return string(out), nil
}

func CipherKey() []byte {
	return []byte(config.AppConfig.JWTSecret)
}
