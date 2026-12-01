# Paquete de datos para el Cargador Inteligente de Álgebra Lineal

## Archivos
- `catalogo_131_ejercicios_algebra_lineal.json`: catálogo estructurado con los 131 numerales y payloads matemáticos para el solver.

## Instrucciones para integrar
1. Cargar este JSON al iniciar el catálogo (no volver a leer el PDF en cada clic).
2. Buscar por `id`.
3. Usar `solver` como identificador de adaptador y `payload` como datos numéricos de entrada.
4. Mantener los racionales escritos como cadenas (por ejemplo, `"1/2"`) para no perder exactitud.
5. Adaptar `payload` al contrato real de cada módulo de la calculadora.
6. No precalcular y pegar resultados: ejecutar los algoritmos actuales y mostrar sus pasos.
7. Validar dimensiones, tipos y campos requeridos antes de modificar un formulario.

## Fuente y cautelas importantes
La fuente de verdad es el PDF oficial de 26 páginas adjunto. Los datos se transcribieron de sus páginas. En los ejercicios 56 y 57 hay datos gráficos:
- **56:** el diagrama muestra flujos externos 80, 60, 30, 40, 100, 90, 20 y 40; el sentido de cada variable interna debe respetarse según las flechas del diagrama.
- **57:** los objetivos de la mezcla son [295 kcal, 9 g proteína, 48 g carbohidratos, 8 g grasa]. La tabla de nutrientes por porción debe leerse directamente de la imagen de la página 13 del PDF; no se inventaron los valores de los dos cereales.

Los ejercicios 64 y 65 contienen expresiones matriciales cuya disposición de paréntesis/escalares debe conservarse tal como aparece en la página 15. Los ejercicios 12-13 incluyen matrices de clasificación; validar visualmente la transcripción con la página original antes de producción.

La guía indica:
- Bisección 109-112: tolerancia 0.01%.
- Bisección 114-116: tolerancia 1.5%, máximo 6 iteraciones.
- Newton-Raphson 117-121: tolerancia general 0.01%.
- Newton-Raphson 122: exactamente 3 iteraciones.
- Newton-Raphson 123: tolerancia 0.001%.
- Newton-Raphson 124-125: tolerancia 0.0001%.
- Jacobi/Gauss-Seidel 126-129: tolerancia 5%.
- Jacobi/Gauss-Seidel 130-131: tolerancia 1%.

## Importante
El JSON contiene los 131 IDs y payloads para los ejercicios transcritos. Antes de declarar el proyecto terminado, el desarrollador debe validar en integración cada adaptador con los formularios reales y revisar las notas `notes` de los ejercicios que dependen de diagramas o notación visual.