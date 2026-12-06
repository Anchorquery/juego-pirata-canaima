# Genera el arte de la prueba "Gran Sabana" con ComfyUI local (debe estar arrancado).
# Uso: powershell -File herramientas\lote_prueba_sabana.ps1
$ErrorActionPreference = "Stop"
$py = "E:\ComfyUI_windows_portable\python_embeded\python.exe"
$gen = Join-Path $PSScriptRoot "generar_imagen.py"
$out = Join-Path $PSScriptRoot "..\arte\fuentes"

function Gen($nombre, $ancho, $alto, $semilla, $prompt, $ref = $null) {
    $destino = Join-Path $out "$nombre.png"
    $argumentos = @($gen, "--prompt", $prompt, "--salida", $destino, "--ancho", $ancho, "--alto", $alto, "--semilla", $semilla)
    if ($ref) { $argumentos += @("--ref", (Join-Path $out "$ref.png")) }
    & $py @argumentos
    if ($LASTEXITCODE -ne 0) { throw "Falló $nombre" }
}

$silueta = "Solid pure black flat silhouette shapes only, no shading, no gradients, no outlines of other colors, crisp clean edges, on a plain pure flat white background, no text."

Gen "fondo-sano" 2048 768 777 "Wide panoramic hand-painted background for a 2D side-scrolling game, no characters. The Gran Sabana in Venezuela at golden dawn: several huge flat-topped tepui mesas with thin waterfalls in the distance, golden savanna grassland, moriche palms, a winding red-brown river, soft volumetric god rays, warm luminous palette, misty layered atmospheric depth, mystical floating light motes. Painterly, detailed, atmospheric, the bottom quarter is plain distant grassland. No text."

Gen "fondo-corrompido" 2048 768 778 "Edit image 1: keep exactly the same composition, the same tepuis, river and palms in the same places, but corrupted by a dark curse at dusk: the sky turns deep violet and black, the tepuis are veiled in purple-black miasma, the palms are withered and blackened, the river becomes dark ink, drifting black ash and a few sickly violet spirit lights, cold desaturated palette with deep shadows. Painterly, atmospheric, no characters, no text." "fondo-sano"

Gen "capa-palmas" 2048 768 101 "A wide horizontal strip of moriche palm trees, small trees and bushes of varying heights spread across the whole width, their bases aligned along the bottom edge of the image, plenty of empty space above. $silueta"

Gen "suelo" 2048 512 202 "A horizontal strip of ground seen from the side for a 2D platformer: the top edge is mostly flat and level at one third of the image height, decorated with small grass tufts and a few small rocks; everything below the top edge is solid black down to the bottom of the image. $silueta"

Gen "hierba-frente" 2048 512 303 "Tall wild grass blades, ferns and reeds growing along the bottom edge of the image across the whole width, varying heights, elegant curved blades. $silueta"

Gen "plataforma" 1024 512 404 "A single floating rock ledge seen from the side for a 2D platformer, with a flat walkable top covered in short grass and roots hanging below, centered. $silueta"

Gen "totem" 512 1024 505 "A single tall carved stone totem pillar with a stylized jaguar face and geometric carvings, standing upright, centered, seen from the front. $silueta"

