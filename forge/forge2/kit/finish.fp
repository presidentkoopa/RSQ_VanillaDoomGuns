// The finish of a Forge 2 gun: reflections that move as the hand turns it, the relief of chips and scratches, lamps that stay lit.
// FXMAP: red how much it reflects, green how sharply, blue how much light it makes itself. RELIEF: a normal map.
// Without custom shaders the game draws the painted skin alone, which is whole by itself.

vec3 F2Relief(vec3 n, vec2 uv)
{
	vec3 m = texture(RELIEF, uv).xyz * 2.0 - 1.0;
	vec3 p1 = dFdx(pixelpos.xyz), p2 = dFdy(pixelpos.xyz);
	vec2 u1 = dFdx(uv), u2 = dFdy(uv);
	vec3 q1 = cross(n, p1), q2 = cross(p2, n);
	vec3 t = q2 * u1.x + q1 * u2.x, b = q2 * u1.y + q1 * u2.y;
	float k = max(dot(t, t), dot(b, b));
	if (k <= 1e-20) return n;
	k = inversesqrt(k);
	return normalize(t * k * m.x - b * k * m.y + n * m.z);
}

// a soft room: light above, a dark horizon, two long lamps overhead and a cool one behind. d is a direction in the world, y up
vec3 F2Room(vec3 d, float sharp)
{
	float s = mix(0.55, 0.06, sharp);
	float up = smoothstep(-0.25 - s, 0.45 + s, d.y);
	vec3 c = mix(vec3(0.010, 0.009, 0.008), vec3(0.10, 0.11, 0.13), up);
	float a = smoothstep(0.16 + s, 0.05 * sharp, abs(dot(d, normalize(vec3(0.80, -0.38, 0.46)))));
	float b = smoothstep(0.12 + s, 0.04 * sharp, abs(dot(d, normalize(vec3(-0.55, -0.42, 0.72)))));
	float w = smoothstep(-0.05, 0.35, d.y);
	c += (a * vec3(0.62, 0.58, 0.52) + b * vec3(0.40, 0.46, 0.58)) * w * mix(0.22, 1.7, sharp * sharp);
	c += vec3(0.07, 0.055, 0.04) * smoothstep(0.2, 0.9, -d.y);
	return c;
}

void SetupMaterial(inout Material mat)
{
	vec2 uv = vTexCoord.st;
	vec4 base = getTexel(uv);
	vec3 fx = texture(FXMAP, uv).rgb;
	vec3 view = normalize(uCameraPos.xyz - pixelpos.xyz);
	vec3 n = normalize(vWorldNormal.xyz);
	if (dot(n, view) < 0.0) n = -n;
	n = F2Relief(n, uv);
	float facing = clamp(dot(n, view), 0.0, 1.0);
	float edge = pow(1.0 - facing, 5.0);
	vec3 r = reflect(-view, n);
	float top = max(max(base.r, base.g), max(base.b, 0.02));
	vec3 tint = mix(vec3(1.0), base.rgb / top, 0.55);           // metal colours what it reflects
	vec3 shine = F2Room(r, fx.g) * (tint * fx.r * (0.20 + 0.85 * top) + vec3(0.35 * edge * fx.r));
	float form = 0.86 + 0.22 * n.y;                             // relief shows in the paint itself too
	mat.Base = vec4(base.rgb * mix(form, 1.0, fx.b) + shine * (1.0 - fx.b), base.a);
	mat.Normal = n;
	mat.Bright = vec4(vec3(fx.b), 0.0);
}
