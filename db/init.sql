-- =====================================================
-- БАЗА ДАННЫХ ДЛЯ ОНЛАЙН-КИНОТЕАТРА
-- PostgreSQL 13+
-- =====================================================

-- 1. ПОЛЬЗОВАТЕЛИ (users)
CREATE TABLE users (
    id SERIAL PRIMARY KEY,
    email VARCHAR(255) NOT NULL UNIQUE,
    password_hash VARCHAR(255) NOT NULL,   -- bcrypt hash
    role VARCHAR(50) DEFAULT 'user',       -- 'user', 'admin'
    is_blocked BOOLEAN DEFAULT FALSE,
    created_at TIMESTAMP DEFAULT NOW()
);

-- 2. ЖАНРЫ (genres)
CREATE TABLE genres (
    id SERIAL PRIMARY KEY,
    name VARCHAR(100) NOT NULL UNIQUE
);

-- 3. ПЕРСОНЫ (актёры, режиссёры) (persons)
CREATE TABLE persons (
    id SERIAL PRIMARY KEY,
    name VARCHAR(255) NOT NULL,
    role VARCHAR(50) NOT NULL,              -- 'actor', 'director'
    UNIQUE(name, role)
);

-- 4. ФИЛЬМЫ (movies)
CREATE TABLE movies (
    id SERIAL PRIMARY KEY,
    title VARCHAR(255) NOT NULL,
    description TEXT,
    release_year INT,
    rating FLOAT DEFAULT 0,
    poster_url TEXT,                        -- ссылка на постер
    trailer_url TEXT,                       -- прямой MP4/HLS URL (CDN Кинопоиска)
    video_url TEXT NOT NULL,                -- ссылка на видеофайл или HLS плейлист
    created_at TIMESTAMP DEFAULT NOW()
);

-- 5. СВЯЗЬ МНОГИЕ-КО-МНОГИМ: фильмы <-> жанры
CREATE TABLE movie_genres (
    movie_id INT NOT NULL REFERENCES movies(id) ON DELETE CASCADE,
    genre_id INT NOT NULL REFERENCES genres(id) ON DELETE CASCADE,
    PRIMARY KEY (movie_id, genre_id)
);

-- 6. СВЯЗЬ МНОГИЕ-КО-МНОГИМ: фильмы <-> персоны
CREATE TABLE movie_persons (
    movie_id INT NOT NULL REFERENCES movies(id) ON DELETE CASCADE,
    person_id INT NOT NULL REFERENCES persons(id) ON DELETE CASCADE,
    PRIMARY KEY (movie_id, person_id)
);

-- 7. ОТЗЫВЫ (reviews)
CREATE TABLE reviews (
    id SERIAL PRIMARY KEY,
    user_id INT NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    movie_id INT NOT NULL REFERENCES movies(id) ON DELETE CASCADE,
    rating INT NOT NULL CHECK (rating >= 1 AND rating <= 5),
    comment TEXT NOT NULL,
    created_at TIMESTAMP DEFAULT NOW(),
    UNIQUE(user_id, movie_id)   -- один пользователь – один отзыв на фильм
);

-- 8. ИЗБРАННОЕ (favorites)
CREATE TABLE favorites (
    user_id INT NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    movie_id INT NOT NULL REFERENCES movies(id) ON DELETE CASCADE,
    added_at TIMESTAMP DEFAULT NOW(),
    PRIMARY KEY (user_id, movie_id)
);

-- 9. ИСТОРИЯ ПРОСМОТРОВ (watch_history)
CREATE TABLE watch_history (
    id SERIAL PRIMARY KEY,
    user_id INT NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    movie_id INT NOT NULL REFERENCES movies(id) ON DELETE CASCADE,
    progress_seconds INT DEFAULT 0,
    last_watch TIMESTAMP DEFAULT NOW(),
    UNIQUE(user_id, movie_id)
);

-- 10. ПРОДУКТЫ (попкорн, напитки и пр.) (products)
CREATE TABLE products (
    id SERIAL PRIMARY KEY,
    name VARCHAR(255) NOT NULL,
    category VARCHAR(100) NOT NULL,      -- 'Попкорн', 'Начос', 'Напитки'
    price DECIMAL(10,2) NOT NULL CHECK (price >= 0),
    image_url TEXT,                       -- ссылка на картинку
    is_available BOOLEAN DEFAULT TRUE,
    created_at TIMESTAMP DEFAULT NOW()
);

-- 11. КОРЗИНА пользователя (cart_items) – временные данные
CREATE TABLE cart_items (
    id SERIAL PRIMARY KEY,
    user_id INT NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    product_type VARCHAR(20) NOT NULL,   -- 'ticket' или 'product'
    item_id INT NOT NULL,                -- movie_id или product_id
    quantity INT NOT NULL CHECK (quantity > 0),
    added_at TIMESTAMP DEFAULT NOW(),
    -- Проверка: если product_type = 'ticket', то item_id ссылается на movies.id, иначе на products.id
    CONSTRAINT check_item_type CHECK (
        (product_type = 'ticket' AND item_id > 0) OR
        (product_type = 'product' AND item_id > 0)
    )
);

-- 12. ЗАКАЗЫ (orders)
CREATE TABLE orders (
    id SERIAL PRIMARY KEY,
    user_id INT NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    order_date TIMESTAMP DEFAULT NOW(),
    total DECIMAL(10,2) NOT NULL,
    status VARCHAR(50) DEFAULT 'pending', -- 'pending', 'paid', 'cancelled'
    payment_qr_data TEXT,                 -- JSON или ссылка на QR
    payment_confirmed_at TIMESTAMP
);

-- 13. ПОЗИЦИИ ЗАКАЗА (order_items)
CREATE TABLE order_items (
    id SERIAL PRIMARY KEY,
    order_id INT NOT NULL REFERENCES orders(id) ON DELETE CASCADE,
    product_type VARCHAR(20) NOT NULL,   -- 'ticket', 'product'
    item_id INT NOT NULL,
    item_name VARCHAR(255) NOT NULL,     -- замороженное название на момент покупки
    price DECIMAL(10,2) NOT NULL,
    quantity INT NOT NULL
);

-- =====================================================
-- ИНДЕКСЫ ДЛЯ ПРОИЗВОДИТЕЛЬНОСТИ
-- =====================================================
CREATE INDEX idx_movies_title ON movies(title);
CREATE INDEX idx_movies_release_year ON movies(release_year);
CREATE INDEX idx_movies_rating ON movies(rating);
CREATE INDEX idx_reviews_movie_id ON reviews(movie_id);
CREATE INDEX idx_favorites_user_id ON favorites(user_id);
CREATE INDEX idx_watch_history_user_id ON watch_history(user_id);
CREATE INDEX idx_cart_items_user_id ON cart_items(user_id);
CREATE INDEX idx_orders_user_id ON orders(user_id);
CREATE INDEX idx_orders_status ON orders(status);

-- =====================================================
-- ТРИГГЕРЫ И ФУНКЦИИ
-- =====================================================

-- Функция обновления среднего рейтинга фильма
CREATE OR REPLACE FUNCTION update_movie_rating()
RETURNS TRIGGER AS $$
BEGIN
    UPDATE movies
    SET rating = (
        SELECT COALESCE(AVG(rating), 0)
        FROM reviews
        WHERE movie_id = NEW.movie_id
    )
    WHERE id = NEW.movie_id;
    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

-- Триггер на добавление/обновление отзыва
CREATE TRIGGER trg_update_rating_after_review
AFTER INSERT OR UPDATE OF rating ON reviews
FOR EACH ROW
EXECUTE FUNCTION update_movie_rating();

-- Триггер на удаление отзыва (тоже пересчитываем рейтинг)
CREATE OR REPLACE FUNCTION update_movie_rating_on_delete()
RETURNS TRIGGER AS $$
BEGIN
    UPDATE movies
    SET rating = (
        SELECT COALESCE(AVG(rating), 0)
        FROM reviews
        WHERE movie_id = OLD.movie_id
    )
    WHERE id = OLD.movie_id;
    RETURN OLD;
END;
$$ LANGUAGE plpgsql;

CREATE TRIGGER trg_update_rating_after_review_delete
AFTER DELETE ON reviews
FOR EACH ROW
EXECUTE FUNCTION update_movie_rating_on_delete();

-- =====================================================
-- НАЧАЛЬНЫЕ ДАННЫЕ (жанры, продукты)
-- =====================================================

-- Жанры
INSERT INTO genres (name) VALUES
('Боевик'), ('Комедия'), ('Драма'), ('Фантастика'), ('Ужасы'),
('Триллер'), ('Мелодрама'), ('Приключения'), ('Анимация'), ('Документальный');

-- Продукты (закуски)
INSERT INTO products (name, category, price, image_url) VALUES
('Попкорн (малый)', 'Попкорн', 150, '🍿'),
('Попкорн (большой)', 'Попкорн', 250, '🍿'),
('Начос с сыром', 'Начос', 200, '🌮'),
('Начос с сальсой', 'Начос', 220, '🌮'),
('Кола 0.5л', 'Напитки', 120, '🥤'),
('Кола 1л', 'Напитки', 180, '🥤'),
('Спрайт 0.5л', 'Напитки', 120, '🥤'),
('Вода 0.5л', 'Напитки', 80, '💧'),
('Чипсы', 'Снеки', 90, '🥔'),
('Крендельки', 'Снеки', 110, '🥨');

-- Начальные данные: пользователи, фильмы, отзывы — см. seed_data.sql

-- =====================================================
-- ДОПОЛНИТЕЛЬНЫЕ СВЯЗИ ДЛЯ ЦЕЛОСТНОСТИ
-- =====================================================

-- Автоматическое удаление корзины при удалении пользователя
-- (ON DELETE CASCADE уже есть)

-- Создание представления для популярных фильмов (по количеству покупок билетов)
CREATE OR REPLACE VIEW popular_movies AS
SELECT
    m.id,
    m.title,
    COUNT(oi.id) AS tickets_sold
FROM movies m
LEFT JOIN order_items oi ON oi.product_type = 'ticket' AND oi.item_id = m.id
LEFT JOIN orders o ON o.id = oi.order_id AND o.status = 'paid'
GROUP BY m.id
ORDER BY tickets_sold DESC;

-- Фильмы с реальными ссылками на трейлеры и видео — перенесены в seed_data.sql