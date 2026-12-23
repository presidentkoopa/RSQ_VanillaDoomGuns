// A SIGHT THAT FLOATS OUT AT THE TARGET. A real red dot is not painted on its glass: it is light sent straight ahead, so it stands on the same far
// thing however the eye moves, and leaves the glass only when the eye does. So the mark is looked up by the way the eye is looking, measured from the
// way the glass faces, and not by where on the glass it falls. MARK: the mark, SPAN across each way from its middle.
// Without custom shaders the game shows the painted glass with the mark on it, as before.
const float SPAN = 0.040;                                      // the tangent of the mark's half width: about 2.3 degrees

void SetupMaterial(inout Material mat)
{
	vec2 uv = vTexCoord.st;
	vec3 p = pixelpos.xyz, v = normalize(p - uCameraPos.xyz);
	vec3 p1 = dFdx(p), p2 = dFdy(p);
	vec2 u1 = dFdx(uv), u2 = dFdy(uv);
	float d = u1.x * u2.y - u2.x * u1.y;
	vec3 mark = vec3(0.0);
	if (abs(d) > 1e-20)
	{
		vec3 across = normalize((p1 * u2.y - p2 * u1.y) / d), down = normalize((p2 * u1.x - p1 * u2.x) / d);
		vec3 ahead = normalize(cross(across, down));
		if (dot(ahead, v) < 0.0) ahead = -ahead;
		vec2 q = vec2(dot(v, across), dot(v, down)) / max(dot(v, ahead), 0.01) / SPAN;
		if (max(abs(q.x), abs(q.y)) < 1.0) mark = texture(MARK, q * 0.5 + 0.5).rgb;
	}
	// Glass that is drawn hides every monster behind it: what is held goes in before them, and leaves its depth. So only the mark is drawn, and the rest
	// of the pane is a hole with nothing in it.
	if (max(mark.r, max(mark.g, mark.b)) < 0.05) discard;
	mat.Base = vec4(mark, 1.0);
	mat.Normal = normalize(vWorldNormal.xyz);
	mat.Bright = vec4(1.0, 1.0, 1.0, 0.0);
}
