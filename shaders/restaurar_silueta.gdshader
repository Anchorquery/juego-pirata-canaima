// Silueta (textura blanca con alfa) teñida con color_corrompido o color_sano
// según la misma onda circular que restaurar_fondo.
shader_type canvas_item;

uniform vec4 color_corrompido : source_color = vec4(0.17, 0.14, 0.25, 1.0);
uniform vec4 color_sano : source_color = vec4(0.42, 0.36, 0.24, 1.0);
uniform vec2 centro = vec2(0.5, 0.5);
uniform float radio = 0.0;
uniform float borde = 0.12;

void fragment() {
	float a = texture(TEXTURE, UV).a;
	vec2 d = SCREEN_UV - centro;
	d.x *= SCREEN_PIXEL_SIZE.y / SCREEN_PIXEL_SIZE.x;
	float t = 1.0 - smoothstep(radio - borde, radio, length(d));
	vec4 c = mix(color_corrompido, color_sano, t);
	COLOR = vec4(c.rgb, c.a * a);
}
