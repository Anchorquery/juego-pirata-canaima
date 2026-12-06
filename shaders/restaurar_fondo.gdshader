// Mezcla la versión corrompida (TEXTURE) con la sana (tex_sano) en una onda circular
// que nace en `centro` (coordenadas de pantalla 0..1) y crece con `radio`.
shader_type canvas_item;

uniform sampler2D tex_sano : source_color, filter_linear;
uniform vec2 centro = vec2(0.5, 0.5);
uniform float radio = 0.0;
uniform float borde = 0.12;
uniform vec4 color_onda : source_color = vec4(0.25, 0.96, 0.85, 1.0);

varying vec4 modulacion;

void vertex() {
	modulacion = COLOR;
}

void fragment() {
	vec4 corrompido = texture(TEXTURE, UV);
	vec4 sano = texture(tex_sano, UV);
	vec2 d = SCREEN_UV - centro;
	d.x *= SCREEN_PIXEL_SIZE.y / SCREEN_PIXEL_SIZE.x;
	float dist = length(d);
	float t = 1.0 - smoothstep(radio - borde, radio, dist);
	vec4 c = mix(corrompido, sano, t);
	float anillo = (1.0 - smoothstep(0.0, borde, abs(dist - radio))) * step(0.001, radio) * (1.0 - step(2.5, radio));
	c.rgb += color_onda.rgb * anillo * 0.35;
	COLOR = c * modulacion;
}
