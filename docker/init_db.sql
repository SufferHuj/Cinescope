-- Точная копия схемы PostgreSQL стенда Cinescope для автономного запуска DB-тестов

CREATE TYPE "Role" AS ENUM ('USER', 'ADMIN', 'SUPER_ADMIN');
CREATE TYPE "Status" AS ENUM ('SUCCESS', 'INVALID_CARD', 'ERROR');

CREATE TABLE genres (
    id SERIAL PRIMARY KEY,
    name TEXT NOT NULL UNIQUE
);

CREATE TABLE users (
    id TEXT PRIMARY KEY,
    email TEXT NOT NULL UNIQUE,
    full_name TEXT NOT NULL,
    password TEXT NOT NULL,
    created_at TIMESTAMP WITHOUT TIME ZONE NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP WITHOUT TIME ZONE NOT NULL,
    verified BOOLEAN NOT NULL DEFAULT FALSE,
    banned BOOLEAN NOT NULL DEFAULT FALSE,
    roles "Role"[]
);

CREATE TABLE movies (
    id SERIAL PRIMARY KEY,
    name TEXT NOT NULL UNIQUE,
    price INTEGER NOT NULL,
    description TEXT NOT NULL,
    image_url TEXT,
    location VARCHAR(3) NOT NULL,
    published BOOLEAN NOT NULL DEFAULT FALSE,
    rating DOUBLE PRECISION NOT NULL DEFAULT 0,
    genre_id INTEGER NOT NULL REFERENCES genres(id) ON UPDATE CASCADE ON DELETE CASCADE,
    created_at TIMESTAMP WITHOUT TIME ZONE NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE reviews (
    movie_id INTEGER NOT NULL,
    user_id TEXT NOT NULL REFERENCES users(id) ON UPDATE CASCADE ON DELETE CASCADE,
    hidden BOOLEAN NOT NULL DEFAULT FALSE,
    text TEXT,
    rating INTEGER NOT NULL,
    created_at TIMESTAMP WITHOUT TIME ZONE NOT NULL DEFAULT CURRENT_TIMESTAMP,
    PRIMARY KEY (user_id, movie_id)
);

CREATE TABLE payments (
    id SERIAL PRIMARY KEY,
    user_id TEXT NOT NULL,
    movie_id INTEGER NOT NULL REFERENCES movies(id) ON UPDATE CASCADE ON DELETE CASCADE,
    status "Status" NOT NULL,
    amount INTEGER NOT NULL,
    total INTEGER NOT NULL,
    created_at TIMESTAMP WITHOUT TIME ZONE NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE accounts_transaction_template (
    "user" TEXT PRIMARY KEY,
    balance INTEGER NOT NULL DEFAULT 0
);

CREATE TABLE tokens (
    token TEXT NOT NULL UNIQUE,
    exp TIMESTAMP WITHOUT TIME ZONE NOT NULL,
    "userId" TEXT NOT NULL REFERENCES users(id) ON UPDATE CASCADE ON DELETE CASCADE,
    user_agent TEXT NOT NULL
);

CREATE INDEX idx_tokens_exp ON tokens (exp);
CREATE INDEX idx_tokens_userid ON tokens ("userId");
CREATE INDEX idx_tokens_userid_exp ON tokens ("userId", exp);

CREATE TABLE user_mail_confirmations (
    email TEXT PRIMARY KEY REFERENCES users(email) ON UPDATE CASCADE ON DELETE CASCADE,
    token TEXT NOT NULL UNIQUE
);

-- Базовые жанры 1..10 (идентичны стенду, используются как FK в тестах фильмов)
INSERT INTO genres (id, name) VALUES
    (1, 'Драма'),
    (2, 'Комедия'),
    (3, 'Фантастика'),
    (4, 'Криминал'),
    (5, 'Триллер'),
    (6, 'Аниме'),
    (7, 'Мюзикл'),
    (8, 'Фэнтези'),
    (9, 'Анимация'),
    (10, 'Военный');

SELECT setval('genres_id_seq', 100, true);
