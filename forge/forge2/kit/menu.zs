// The set's row in the Options menu, and in the short one QuestZDoom shows when Simple Options is on (which older engines have not got).
class OptionMenuItem@P@_Link : OptionMenuItemSubmenu
{
	OptionMenuItem@P@_Link Init(OptionMenuDescriptor desc, String label, Name command)
	{
		if (desc && desc.mMenuName == 'OptionsMenu')
		{
			let simple = OptionMenuDescriptor(MenuDescriptor.GetDescriptor('OptionsMenuSimple'));
			if (simple)
			{
				int at = simple.mItems.Size();
				for (int i = 0; i < simple.mItems.Size(); i++) { Name a = simple.mItems[i].GetAction(); if (a == 'OptionsMenuFull') { at = i; break; } }
				simple.mItems.Insert(at, new("OptionMenuItemSubmenu").Init(label, command));
			}
		}
		Super.Init(label, command);
		return self;
	}
}

// The RSQ series' tooltip panel (RSQ_UBQSeries tools/rsmenu/rsmenu_template.zs), this set's own copy.
class @P@_TipMenu : OptionMenu
{
	const NAVY = 0xFF0E0A1C;
	const BAND = 0xFF1A1733;
	const DIM  = 0xFF6E6E78;

	int lastSel;
	int fadeTic;      // tics since the highlight moved (the text fades in over 6)
	double curY;      // the panel's top, eased toward the row
	bool placed;
	Color accent;
	TextureID icon;

	override void Init(Menu parent, OptionMenuDescriptor desc)
	{
		Super.Init(parent, desc);
		lastSel = -2;
		String pk = "RSTIP_" .. mDesc.mMenuName .. "__";
		String a = Look(pk .. "ACCENT");
		accent = a != "" ? Color(0xFF000000 | a.ToInt(16)) : Color(0xFFD070E0);
		String ic = Look(pk .. "ICON");
		if (ic != "") icon = TexMan.CheckForTexture(ic, TexMan.Type_Any);
	}

	override void Ticker()
	{
		Super.Ticker();
		if (mDesc.mSelectedItem != lastSel) { lastSel = mDesc.mSelectedItem; fadeTic = 0; }
		else fadeTic++;
	}

	static String Key(Name page, String label)
	{
		String k = "RSTIP_" .. page .. "_";
		int n = int(label.Length());
		for (int i = 0; i < n; i++)
		{
			int c = int(label.ByteAt(i));
			if ((c >= 48 && c <= 57) || (c >= 65 && c <= 90) || (c >= 97 && c <= 122)) k.AppendCharacter(c);
		}
		return k;
	}

	// the widest selectable label among rows a..b (clipped to the page), in screen pixels
	double WidestLabel(int a, int b, double cx)
	{
		double w = 0;
		for (int i = max(0, a); i <= min(mDesc.mItems.Size() - 1, b); i++)
		{
			let r = mDesc.mItems[i];
			if (r && r.Selectable()) w = max(w, Menu.OptionWidth(StringTable.Localize(r.mLabel)) * cx);
		}
		return w;
	}

	static String Look(String k)
	{
		String t = StringTable.Localize("$" .. k);
		return (t == k) ? "" : t;
	}

	static CVar RowCVar(OptionMenuItem it)
	{
		if (it is "OptionMenuItemOption") return OptionMenuItemOption(it).mCVar;
		if (it is "OptionMenuItemSlider") return OptionMenuItemSlider(it).mCVar;
		return null;
	}

	override void Drawer()
	{
		Super.Drawer();
		int sel = mDesc.mSelectedItem;
		if (sel < 0 || sel >= mDesc.mItems.Size()) return;
		let it = mDesc.mItems[sel];
		if (!it.Selectable()) return;
		String k = Key(mDesc.mMenuName, it.mLabel);
		String tip = Look(k);
		if (tip == "") return;
		// the row's own colour and icon when it has them (a mod's row in Radiant Silvergun Options), else the page's
		Color acc = accent;
		TextureID ico = icon;
		String ra = Look(k .. "_A");
		if (ra != "") acc = Color(0xFF000000 | ra.ToInt(16));
		String ri = Look(k .. "_I");
		if (ri != "") { TextureID t = TexMan.CheckForTexture(ri, TexMan.Type_Any); if (t.IsValid()) ico = t; }

		double cx = CleanXfac_1, cy = CleanYfac_1;
		int sw = screen.GetWidth(), sh = screen.GetHeight();
		double fh = OptionMenuSettings.mLinespacing * cy;   // one row: every size below is a share of it

		// the free column: from the edge to the widest label BESIDE THE PANEL, less a gap. The panel opens downward from the
		// highlighted row or upward to it, whichever side's 7 rows have the shorter labels (owner 2026-12-16: measured over
		// the whole page, one long label anywhere, Radiant Silvergun Options' "Reset All RSQ Mods to Default" or LegenDoom
		// Lite's, left no room on any row).
		double wDown = WidestLabel(sel, sel + 7, cx), wUp = WidestLabel(sel - 7, sel, cx);
		bool up = wUp < wDown;
		double widest = up ? wUp : wDown;
		double labelLeft = GetIndent() - widest;
		double x0 = fh * 0.3;
		double w = min(labelLeft - fh * 0.9 - x0, fh * 12);
		bool side = w >= fh * 5;
		if (!side) w = min(sw - 2 * x0, fh * 20);   // too narrow: a band under the list instead

		int row = sel < mDesc.mScrollTop ? sel : sel - mDesc.mScrollPos;
		double rowY = mDesc.mDrawTop * cy + row * fh;

		Font fb = NewSmallFont;
		Font fl = SmallFont;
		double s = (fh * 0.92) / fb.GetHeight();
		double pad = fh * 0.45;
		double ih = fh * 1.9, iw = 0;   // the icon: 1.9 rows tall, its own width (a wide sprite pushes the name right)
		if (ico.IsValid())
		{
			Vector2 isz = TexMan.GetScaledSize(ico);
			iw = isz.y > 0 ? ih * isz.x / isz.y : ih;
		}
		double iconW = iw > 0 ? pad * 0.4 + iw + pad * 0.5 : pad;
		let lines = fb.BreakLines(tip, int((w - 2 * pad) / s));
		double lh = fb.GetHeight() * s + fh * 0.08;
		double headH = fh * 1.5;
		String dshow = Look(k .. "_D");
		double footH = dshow != "" ? fh * 1.0 : 0;
		double h = headH + pad + lines.Count() * lh + pad * 0.6 + footH + pad * 0.4;

		double want;
		if (side) want = clamp(up ? rowY + fh - h : rowY - headH * 0.5 + fh * 0.5, fh * 0.3, sh - h - fh * 0.3);
		else
		{
			x0 = (sw - w) / 2;
			want = sh - h - fh * 0.3;
			int vrow = VisBottom < mDesc.mScrollTop ? VisBottom : VisBottom - mDesc.mScrollPos;
			// NEVER NO PANEL (owner 2026-12-16 12:10: "why do so many menus not have the tooltips i asked for?"): a page
			// that fills the screen left no room under its rows either, and the panel was not drawn at all. Now it goes over
			// the half of the screen away from the highlighted row (solid, so the rows under it do not show through)
			if (mDesc.mDrawTop * cy + (vrow + 1) * fh > want) want = rowY > sh * 0.5 ? fh * 0.3 : sh - h - fh * 0.3;
		}
		if (!placed) { curY = want; placed = true; }
		curY += (want - curY) * 0.35;
		double y0 = curY;

		double t = MenuTime() + System.GetTimeFrac();
		double pulse = 0.65 + 0.35 * sin(t * 9.0);
		double fade = clamp((fadeTic + System.GetTimeFrac()) / 6.0, 0.0, 1.0);

		// body, band, edge
		screen.Dim(NAVY, 0.88, int(x0), int(y0), int(w), int(h));
		screen.Dim(BAND, 0.95, int(x0), int(y0), int(w), int(headH));
		screen.Dim(acc, 0.55, int(x0), int(y0 + headH - 1), int(w), 2);
		Edge(x0, y0, w, h, max(1.0, fh * 0.09), acc, int(255 * pulse));

		// the line to the row
		if (side)
		{
			double ly = rowY + fh * 0.45;
			double lx0 = x0 + w, lx1 = labelLeft - fh * 0.3;
			double ay = clamp(ly, y0 + fh * 0.5, y0 + h - fh * 0.5);
			screen.DrawThickLine(lx0, ay, lx0 + fh * 0.3, ay, max(1.0, fh * 0.1), acc, int(255 * pulse));
			screen.DrawThickLine(lx0 + fh * 0.3, ay, lx1, ly, max(1.0, fh * 0.07), acc, int(170 * pulse));
		}

		// header: the mod's icon out over the corner, bobbing, and the row's name
		if (iw > 0)
		{
			screen.DrawTexture(ico, false, x0 + pad * 0.4, y0 - fh * 0.55 + sin(t * 6.0) * fh * 0.06,
				DTA_DestWidthF, iw, DTA_DestHeightF, ih);
		}
		String head = StringTable.Localize(it.mLabel);
		head = head.MakeUpper();
		double hs = (fh * 0.8) / fl.GetHeight();
		double room = w - iconW - pad * 0.5;
		if (fl.StringWidth(head) * hs > room) hs = room / fl.StringWidth(head);
		screen.DrawText(fl, Font.CR_WHITE, x0 + iconW, y0 + (headH - fl.GetHeight() * hs) * 0.5, head,
			DTA_ScaleX, hs, DTA_ScaleY, hs, DTA_Color, acc);

		// the tip, fading in when the highlight moves
		double ty = y0 + headH + pad;
		for (int i = 0; i < lines.Count(); i++)
		{
			screen.DrawText(fb, Font.CR_WHITE, x0 + pad, ty, lines.StringAt(i),
				DTA_ScaleX, s, DTA_ScaleY, s, DTA_Alpha, 0.92 * fade);
			ty += lh;
		}

		// the default, gold with "Changed" when the setting is not at it
		if (footH > 0)
		{
			double fy = y0 + h - footH;
			screen.Dim(DIM, 0.6, int(x0 + pad), int(fy - fh * 0.15), int(w - 2 * pad), 1);
			let cv = RowCVar(it);
			bool changed = false;
			if (cv)
			{
				String raw = Look(k .. "_V");
				if (raw != "") changed = abs(cv.GetFloat() - raw.ToDouble()) > 0.001;
			}
			double fs = (fh * 0.72) / fb.GetHeight();
			screen.DrawText(fb, changed ? Font.CR_GOLD : Font.CR_DARKGRAY, x0 + pad, fy + fh * 0.12, "Default  " .. dshow,
				DTA_ScaleX, fs, DTA_ScaleY, fs);
			if (changed)
			{
				String m = "Changed";
				screen.DrawText(fb, Font.CR_GOLD, x0 + w - pad - fb.StringWidth(m) * fs, fy + fh * 0.12, m,
					DTA_ScaleX, fs, DTA_ScaleY, fs, DTA_Alpha, 0.6 + 0.4 * pulse);
			}
		}
	}

	static void Edge(double x, double y, double w, double h, double th, Color c, int a)
	{
		screen.DrawThickLine(x, y, x + w, y, th, c, a);
		screen.DrawThickLine(x, y + h, x + w, y + h, th, c, a);
		screen.DrawThickLine(x, y, x, y + h, th, c, a);
		screen.DrawThickLine(x + w, y, x + w, y + h, th, c, a);
	}
}
