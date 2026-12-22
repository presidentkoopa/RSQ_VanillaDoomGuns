// The finish of a Forge 2 gun, lit live: what it is made of, how it has worn, and every dent in it, as the hand turns it.
// FXMAP: red how much it reflects, green how sharply, blue how much light it makes itself. RELIEF: red and green its slope, blue how much
// of the shared fine grain shows. MICRO: that grain, a tile about three centimetres across: red and green its slope, blue its height.
// Without custom shaders the game draws the painted skin alone, which is whole by itself.

// a slope in the picture, turned into the world
vec3 F2Lean(vec3 n, vec2 uv, vec2 m)
{
	vec3 p1 = dFdx(pixelpos.xyz), p2 = dFdy(pixelpos.xyz);
	vec2 u1 = dFdx(uv), u2 = dFdy(uv);
	vec3 q1 = cross(n, p1), q2 = cross(p2, n);
	vec3 t = q2 * u1.x + q1 * u2.x, b = q2 * u1.y + q1 * u2.y;
	float k = max(dot(t, t), dot(b, b));
	if (k <= 1e-20) return n;
	k = inversesqrt(k);
	return normalize(n + t * k * m.x - b * k * m.y);
}

// a soft room: light above, a dark horizon, two long lamps overhead and a cool one behind. d is a direction in the world, y up
vec3 F2Room(vec3 d, float sharp)
{
	float s = mix(0.60, 0.035, sharp);
	float up = smoothstep(-0.22 - s, 0.42 + s, d.y);
	vec3 c = mix(vec3(0.012, 0.010, 0.009), vec3(0.115, 0.118, 0.124), up);
	c += vec3(0.055, 0.05, 0.045) * smoothstep(0.14 + s, 0.0, abs(d.y - 0.05));
	float a = smoothstep(0.17 + s, 0.06 * sharp, abs(dot(d, normalize(vec3(0.80, -0.38, 0.46)))));
	float b = smoothstep(0.13 + s, 0.05 * sharp, abs(dot(d, normalize(vec3(-0.55, -0.42, 0.72)))));
	float w = smoothstep(-0.02, 0.32, d.y);
	c += (a * vec3(1.0, 0.92, 0.80) + b * vec3(0.62, 0.74, 0.95)) * w * mix(0.10, 0.80, sharp * sharp);
	c += vec3(0.10, 0.075, 0.05) * smoothstep(0.15, 0.9, -d.y);
	return c;
}

void SetupMaterial(inout Material mat)
{
	vec2 uv = vTexCoord.st;
	vec4 base = getTexel(uv);
	vec3 fx = texture(FXMAP, uv).rgb;
	vec3 rel = texture(RELIEF, uv).rgb;
	vec3 view = normalize(uCameraPos.xyz - pixelpos.xyz);
	vec3 flatN = normalize(vWorldNormal.xyz);
	if (dot(flatN, view) < 0.0) flatN = -flatN;

	// the grain, the same size on every gun: how many map units one turn of the picture covers says how often the tile goes in it
	float units = (length(dFdx(pixelpos.xyz)) + length(dFdy(pixelpos.xyz))) / max(length(dFdx(uv)) + length(dFdy(uv)), 1e-7);
	float often = exp2(floor(log2(max(units / 0.62, 1.0)) + 0.5));
	vec3 g1 = texture(MICRO, uv * often).rgb, g2 = texture(MICRO, uv.yx * often * 3.0 + 0.37).rgb;
	vec2 grain = (g1.xy - 0.5) * 1.15 + (g2.yx - 0.5) * 0.55;
	float low = (g1.b * 0.65 + g2.b * 0.35 - 0.5) * rel.b;

	vec2 slope = (rel.xy * 2.0 - 1.0) + grain * rel.b;
	vec3 n = F2Lean(flatN, uv, slope);
	float gloss = clamp(fx.g * (1.0 + 0.55 * low), 0.0, 1.0);

	float facing = clamp(dot(n, view), 0.0, 1.0);
	float edge = pow(1.0 - facing, 5.0);
	float metal = smoothstep(0.40, 0.66, fx.r);
	vec3 paint = base.rgb * (1.0 + 0.85 * low);
	// relief in the paint itself: a light overhead and the eye's own, against what the bare shape would have had
	vec3 sky = normalize(vec3(0.30, 0.86, 0.22));
	float lean = 1.05 * (dot(n, sky) - dot(flatN, sky)) + 0.75 * (facing - clamp(dot(flatN, view), 0.0, 1.0));
	paint *= clamp(1.0 + lean, 0.25, 1.9);

	vec3 f0 = mix(vec3(0.045 + 0.22 * fx.r), 0.14 + 1.25 * paint, metal);
	vec3 shine = F2Room(reflect(-view, n), gloss) * (f0 + (1.0 - f0) * edge * gloss * 0.9) * mix(1.0, 1.15, metal) * smoothstep(0.0, 0.10, fx.r + fx.g * 0.3);
	float wet = smoothstep(0.86, 0.96, fx.g) * (1.0 - metal);
	vec3 skin = F2Lean(flatN, uv, (rel.xy * 2.0 - 1.0) * 1.5);
	float rim = pow(1.0 - clamp(dot(skin, view), 0.0, 1.0), 4.0);
	shine += wet * F2Room(reflect(-view, skin), 1.0) * (0.10 + 0.75 * rim);
	float spark = pow(clamp(dot(reflect(-view, skin), normalize(vec3(0.25, 0.90, 0.30))), 0.0, 1.0), 60.0);
	shine += wet * spark * vec3(0.95, 0.90, 0.85) * 0.55;
	mat.Base = vec4(mix(paint * mix(1.0, 0.72, metal) + shine, base.rgb, fx.b), base.a);
	mat.Normal = n;
	mat.Bright = vec4(vec3(fx.b), 0.0);
}
