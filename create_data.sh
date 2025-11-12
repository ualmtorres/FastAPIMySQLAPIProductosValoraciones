#!/bin/bash

# Crear categorías
echo "Creando categorías..."
curl -X POST "http://localhost:8000/api/categories/" \
     -H "Content-Type: application/json" \
     -d '{"name": "Electronics", "description": "Dispositivos electrónicos", "parentId": null}'

curl -X POST "http://localhost:8000/api/categories/" \
     -H "Content-Type: application/json" \
     -d '{"name": "Laptops", "description": "Computadoras portátiles", "parentId": 1}'

curl -X POST "http://localhost:8000/api/categories/" \
     -H "Content-Type: application/json" \
     -d '{"name": "Books", "description": "Libros y literatura", "parentId": null}'

# Crear productos
echo "Creando productos..."
curl -X POST "http://localhost:8000/api/products/" \
     -H "Content-Type: application/json" \
     -d '{"name": "Laptop Dell", "description": "Laptop potente para trabajo", "price": 1200.0, "categoryId": "1"}'

curl -X POST "http://localhost:8000/api/products/" \
     -H "Content-Type: application/json" \
     -d '{"name": "Libro de Python", "description": "Guía completa de Python", "price": 25.0, "categoryId": "3"}'

# Crear reseñas
echo "Creando reseñas..."
curl -X POST "http://localhost:8000/api/reviews/" \
     -H "Content-Type: application/json" \
     -d '{"productId": 1, "userId": "user123", "username": "Juan", "rating": 5.0, "comment": "Excelente laptop, muy rápida"}'

curl -X POST "http://localhost:8000/api/reviews/" \
     -H "Content-Type: application/json" \
     -d '{"productId": 2, "userId": "user456", "username": "Ana", "rating": 4.0, "comment": "Buen libro, pero algo básico"}'

echo "Datos creados exitosamente."