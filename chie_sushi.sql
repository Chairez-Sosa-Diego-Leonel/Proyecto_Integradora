-- phpMyAdmin SQL Dump
-- version 5.2.1
-- https://www.phpmyadmin.net/
--
-- Servidor: 127.0.0.1
-- Tiempo de generación: 05-12-2026 a las 23:56:30
-- Versión del servidor: 10.4.32-MariaDB
-- Versión de PHP: 8.0.30

SET SQL_MODE = "NO_AUTO_VALUE_ON_ZERO";
START TRANSACTION;
SET time_zone = "+00:00";


/*!40101 SET @OLD_CHARACTER_SET_CLIENT=@@CHARACTER_SET_CLIENT */;
/*!40101 SET @OLD_CHARACTER_SET_RESULTS=@@CHARACTER_SET_RESULTS */;
/*!40101 SET @OLD_COLLATION_CONNECTION=@@COLLATION_CONNECTION */;
/*!40101 SET NAMES utf8mb4 */;

--
-- Base de datos: `chie_sushi`
--

-- --------------------------------------------------------

--
-- Estructura de tabla para la tabla `clientes`
--

CREATE TABLE `clientes` (
  `id` int(3) NOT NULL,
  `nombre` text NOT NULL,
  `apellido` text NOT NULL,
  `telefono` char(10) NOT NULL,
  `correo` varchar(20) NOT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

--
-- Volcado de datos para la tabla `clientes`
--

INSERT INTO `clientes` (`id`, `nombre`, `apellido`, `telefono`, `correo`) VALUES
(1, 'Eleazar', 'Gonzalez', '66464', 'eleaza@gmail.com'),
(2, 'Leonardo', 'Delgado', '6185373542', 'leo@gmail.com'),
(3, 'Eleazar', 'Gonzalez', '6183592131', 'eleazar@gmail.com');

-- --------------------------------------------------------

--
-- Estructura de tabla para la tabla `detalle_venta`
--

CREATE TABLE `detalle_venta` (
  `id` int(3) NOT NULL,
  `venta_id` int(3) NOT NULL,
  `producto_id` int(3) NOT NULL,
  `cantidad` int(3) NOT NULL,
  `precio` decimal(7,2) NOT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

--
-- Volcado de datos para la tabla `detalle_venta`
--

INSERT INTO `detalle_venta` (`id`, `venta_id`, `producto_id`, `cantidad`, `precio`) VALUES
(1, 1, 1, 3, 85.00),
(2, 2, 2, 3, 120.00),
(3, 2, 5, 2, 100.00),
(4, 2, 6, 1, 95.00),
(5, 3, 1, 3, 85.00),
(6, 4, 1, 2, 85.00),
(7, 4, 7, 2, 90.00);

-- --------------------------------------------------------

--
-- Estructura de tabla para la tabla `inventario`
--

CREATE TABLE `inventario` (
  `id` int(3) NOT NULL,
  `codigo` varchar(20) NOT NULL,
  `producto` varchar(30) NOT NULL,
  `categoria` text NOT NULL,
  `almacen` varchar(30) NOT NULL DEFAULT 'Principal',
  `fecha_ingreso` date NOT NULL,
  `ultimo_conteo` date NOT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

--
-- Volcado de datos para la tabla `inventario`
--

INSERT INTO `inventario` (`id`, `codigo`, `producto`, `categoria`, `almacen`, `fecha_ingreso`, `ultimo_conteo`) VALUES
(1, 'ING-001', 'Arroz para sushi', 'Granos', 'Principal', '2026-11-13', '2026-11-13'),
(2, 'ING-002', 'Atún', 'Pescados', 'Principal', '2026-11-13', '2026-11-13'),
(3, 'ING-003', 'Salmón', 'Pescados', 'Principal', '2026-11-13', '2026-11-13'),
(4, 'ING-004', 'Nori', 'Algas', 'Principal', '2026-11-13', '2026-11-13'),
(5, 'ING-005', 'Aguacate', 'Verduras', 'Principal', '2026-11-13', '2026-11-13'),
(6, 'ING-006', 'Pepino', 'Verduras', 'Principal', '2026-11-13', '2026-11-13'),
(7, 'ING-007', 'Queso crema', 'Lácteos', 'Principal', '2026-11-13', '2026-11-13'),
(8, 'ING-008', 'Camarón', 'Mariscos', 'Principal', '2026-11-13', '2026-11-13'),
(9, 'ING-009', 'Surimi', 'Mariscos', 'Principal', '2026-11-13', '2026-11-13'),
(10, 'ING-010', 'Ajonjolí', 'Condimentos', 'Principal', '2026-11-13', '2026-11-13'),
(12, '11', 'HOKSJD', 'DHDH', 'Principal', '2026-11-25', '2026-11-25');

-- --------------------------------------------------------

--
-- Estructura de tabla para la tabla `productos`
--

CREATE TABLE `productos` (
  `id` int(3) NOT NULL,
  `nombre` text NOT NULL,
  `precio` decimal(7,2) NOT NULL,
  `orden` int(3) NOT NULL DEFAULT 0
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

--
-- Volcado de datos para la tabla `productos`
--

INSERT INTO `productos` (`id`, `nombre`, `precio`, `orden`) VALUES
(1, 'California', 85.00, 0),
(2, 'Mar y Tierra', 120.00, 1),
(3, 'Rollo empanizado', 90.00, 2),
(4, 'Rollo especial', 95.00, 3),
(5, 'Rollo tempura', 100.00, 4),
(6, 'Rollo crujiente', 95.00, 5),
(7, 'California especial', 90.00, 6),
(8, 'Rollo de la casa', 110.00, 7);

-- --------------------------------------------------------

--
-- Estructura de tabla para la tabla `usuarios`
--

CREATE TABLE `usuarios` (
  `id` int(3) NOT NULL,
  `usuario` varchar(20) NOT NULL,
  `clave_hash` varchar(20) NOT NULL,
  `nombre` text NOT NULL,
  `rol` varchar(20) NOT NULL DEFAULT 'empleado'
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

--
-- Volcado de datos para la tabla `usuarios`
--

INSERT INTO `usuarios` (`id`, `usuario`, `clave_hash`, `nombre`, `rol`) VALUES
(1, 'Axolote', '1234', 'Leonardo', 'admin'),
(2, 'EcielGR', '4321', 'Eleazar', 'empleado');

-- --------------------------------------------------------

--
-- Estructura de tabla para la tabla `ventas`
--

CREATE TABLE `ventas` (
  `id` int(3) NOT NULL,
  `fecha` datetime NOT NULL,
  `cliente_id` int(3) NOT NULL,
  `usuario_id` int(3) NOT NULL,
  `total` decimal(7,2) NOT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

--
-- Volcado de datos para la tabla `ventas`
--

INSERT INTO `ventas` (`id`, `fecha`, `cliente_id`, `usuario_id`, `total`) VALUES
(1, '2026-11-24 11:41:08', 1, 1, 255.00),
(2, '2026-11-25 23:18:09', 2, 1, 655.00),
(3, '2026-12-05 14:39:55', 3, 1, 255.00),
(4, '2026-12-05 16:37:28', 3, 1, 350.00);

--
-- Índices para tablas volcadas
--

--
-- Indices de la tabla `clientes`
--
ALTER TABLE `clientes`
  ADD PRIMARY KEY (`id`),
  ADD UNIQUE KEY `telefono` (`telefono`);

--
-- Indices de la tabla `detalle_venta`
--
ALTER TABLE `detalle_venta`
  ADD PRIMARY KEY (`id`),
  ADD KEY `venta_id` (`venta_id`),
  ADD KEY `producto_id` (`producto_id`);

--
-- Indices de la tabla `inventario`
--
ALTER TABLE `inventario`
  ADD PRIMARY KEY (`id`),
  ADD UNIQUE KEY `codigo` (`codigo`);

--
-- Indices de la tabla `productos`
--
ALTER TABLE `productos`
  ADD PRIMARY KEY (`id`),
  ADD UNIQUE KEY `nombre` (`nombre`) USING HASH;

--
-- Indices de la tabla `usuarios`
--
ALTER TABLE `usuarios`
  ADD PRIMARY KEY (`id`),
  ADD UNIQUE KEY `usuario` (`usuario`);

--
-- Indices de la tabla `ventas`
--
ALTER TABLE `ventas`
  ADD PRIMARY KEY (`id`),
  ADD KEY `cliente_id` (`cliente_id`),
  ADD KEY `usuario_id` (`usuario_id`);

--
-- AUTO_INCREMENT de las tablas volcadas
--

--
-- AUTO_INCREMENT de la tabla `clientes`
--
ALTER TABLE `clientes`
  MODIFY `id` int(3) NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=4;

--
-- AUTO_INCREMENT de la tabla `detalle_venta`
--
ALTER TABLE `detalle_venta`
  MODIFY `id` int(3) NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=8;

--
-- AUTO_INCREMENT de la tabla `inventario`
--
ALTER TABLE `inventario`
  MODIFY `id` int(3) NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=13;

--
-- AUTO_INCREMENT de la tabla `productos`
--
ALTER TABLE `productos`
  MODIFY `id` int(3) NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=10;

--
-- AUTO_INCREMENT de la tabla `usuarios`
--
ALTER TABLE `usuarios`
  MODIFY `id` int(3) NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=3;

--
-- AUTO_INCREMENT de la tabla `ventas`
--
ALTER TABLE `ventas`
  MODIFY `id` int(3) NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=5;

--
-- Restricciones para tablas volcadas
--

--
-- Filtros para la tabla `detalle_venta`
--
ALTER TABLE `detalle_venta`
  ADD CONSTRAINT `detalle_venta_ibfk_1` FOREIGN KEY (`venta_id`) REFERENCES `ventas` (`id`) ON DELETE CASCADE,
  ADD CONSTRAINT `detalle_venta_ibfk_2` FOREIGN KEY (`producto_id`) REFERENCES `productos` (`id`);

--
-- Filtros para la tabla `ventas`
--
ALTER TABLE `ventas`
  ADD CONSTRAINT `ventas_ibfk_1` FOREIGN KEY (`cliente_id`) REFERENCES `clientes` (`id`),
  ADD CONSTRAINT `ventas_ibfk_2` FOREIGN KEY (`usuario_id`) REFERENCES `usuarios` (`id`);
COMMIT;

/*!40101 SET CHARACTER_SET_CLIENT=@OLD_CHARACTER_SET_CLIENT */;
/*!40101 SET CHARACTER_SET_RESULTS=@OLD_CHARACTER_SET_RESULTS */;
/*!40101 SET COLLATION_CONNECTION=@OLD_COLLATION_CONNECTION */;
