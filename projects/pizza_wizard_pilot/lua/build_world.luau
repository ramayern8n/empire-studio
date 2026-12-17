-- Constroi a Arena (dia dourado) e a Sala Escura em Workspace. Rodar em Edit. Idempotente.
local W = workspace
local function fresh(name)
	local o = W:FindFirstChild(name)
	if o then o:Destroy() end
	local f = Instance.new("Folder")
	f.Name = name
	f.Parent = W
	return f
end
local function C(h) return Color3.fromHex(h) end
local function P(parent, size, cf, color, mat, extra)
	local p = Instance.new("Part")
	p.Anchored = true
	p.CanCollide = false
	p.CastShadow = true
	p.Size = size
	p.CFrame = cf
	p.Color = C(color)
	p.Material = mat or Enum.Material.SmoothPlastic
	p.TopSurface = Enum.SurfaceType.Smooth
	p.BottomSurface = Enum.SurfaceType.Smooth
	if extra then for k, v in extra do p[k] = v end end
	p.Parent = parent
	return p
end
local function light(part, color, br, range, shadows)
	local l = Instance.new("PointLight")
	l.Color = C(color)
	l.Brightness = br
	l.Range = range
	l.Shadows = shadows or false
	l.Parent = part
	return l
end

-- limpa restos do teste
for _, n in { "Floor", "Wall", "TestR15", "Baseplate", "SpawnLocation" } do
	local o = W:FindFirstChild(n)
	if o then o:Destroy() end
end
for _, o in W:GetChildren() do
	if o:IsA("Part") and o.Shape == Enum.PartType.Ball and o.Material == Enum.Material.Neon then o:Destroy() end
end

------------------------------------------------------------------ ARENA
local A = fresh("Arena")
local SAND, STONE, DARK = "#d9b27a", "#9b9384", "#5d574d"
-- chao
P(A, Vector3.new(2, 96, 96), CFrame.new(0, -1, 0) * CFrame.Angles(0, 0, math.rad(90)), SAND, Enum.Material.Sand).Shape = Enum.PartType.Cylinder
P(A, Vector3.new(0.12, 34, 34), CFrame.new(0, 0.03, 0) * CFrame.Angles(0, 0, math.rad(90)), "#f2b705", Enum.Material.Neon).Shape = Enum.PartType.Cylinder
P(A, Vector3.new(0.14, 32.2, 32.2), CFrame.new(0, 0.05, 0) * CFrame.Angles(0, 0, math.rad(90)), SAND, Enum.Material.Sand).Shape = Enum.PartType.Cylinder
P(A, Vector3.new(0.12, 14, 14), CFrame.new(0, 0.07, 0) * CFrame.Angles(0, 0, math.rad(90)), "#c89a5e", Enum.Material.Sand).Shape = Enum.PartType.Cylinder
-- anel de muro baixo + torres de luz
local R = 47
for i = 0, 35 do
	local th = i / 36 * math.pi * 2
	local base = CFrame.new(0, 0, 0) * CFrame.Angles(0, th, 0) * CFrame.new(0, 0, -R)
	P(A, Vector3.new(9, 7, 3), base * CFrame.new(0, 3.5, 0), STONE, Enum.Material.Brick)
	if i % 2 == 0 then
		P(A, Vector3.new(2.2, 2, 3.4), base * CFrame.new(0, 8, 0), STONE, Enum.Material.Brick)
	end
	if i % 4 == 0 then
		P(A, Vector3.new(3, 9, 3.6), base * CFrame.new(0, 4.5, 0.2), DARK, Enum.Material.Cobblestone)
		local lamp = P(A, Vector3.new(1.4, 2, 1.4), base * CFrame.new(0, 10.2, -0.3), "#ffb347", Enum.Material.Neon)
		light(lamp, "#ffa94d", 4, 30, false)
	end
end
-- arquibancadas (3 degraus) com torcida
local seed = Random.new(7)
local crowdCols = { "#e8e1d0", "#2f5d8a", "#c1442e", "#3d8a5a", "#e8c35a", "#cfcfcf", "#d17a22", "#1e2b66" }
local skins = { "#ffd1a6", "#e8b48a", "#c68642", "#8d5524", "#f0c19c", "#a9744f" }
for tier = 1, 3 do
	local rad = R + 4 + tier * 4
	local h = 6 + tier * 3.2
	for i = 0, 35 do
		local th = i / 36 * math.pi * 2
		local base = CFrame.Angles(0, th, 0) * CFrame.new(0, 0, -rad)
		P(A, Vector3.new(10.6, h, 4.2), base * CFrame.new(0, h / 2, 0), "#7c766a", Enum.Material.Concrete)
		for k = 1, 3 do
			if seed:NextNumber() < 0.8 then
				local off = (k - 2) * 3
				local cf = base * CFrame.new(off, h + 1.3, 0.3)
				local body = P(A, Vector3.new(1.7, 2.2, 1.1), cf, crowdCols[seed:NextInteger(1, #crowdCols)], Enum.Material.Fabric)
				P(A, Vector3.new(1.3, 1.3, 1.3), cf * CFrame.new(0, 1.7, 0), skins[seed:NextInteger(1, #skins)], Enum.Material.SmoothPlastic)
				P(A, Vector3.new(1.4, 0.5, 1.4), cf * CFrame.new(0, 2.45, 0.05), ({ "#2b1b12", "#85482a", "#e8c35a", "#1a1a1a", "#c1442e" })[seed:NextInteger(1, 5)])
			end
		end
	end
end
-- castelo de fundo (lado +Z): parede alta, rosacea de vitral, torres e telhados
local CZ = 118
P(A, Vector3.new(150, 64, 10), CFrame.new(0, 32, CZ), "#8f8878", Enum.Material.Brick)
for _, x in { -62, 62 } do
	local tw = P(A, Vector3.new(90, 26, 26), CFrame.new(x, 45, CZ - 6) * CFrame.Angles(0, 0, math.rad(90)), "#857e70", Enum.Material.Brick)
	tw.Shape = Enum.PartType.Cylinder
	P(A, Vector3.new(34, 26, 34), CFrame.new(x, 103, CZ - 6), "#2a2e8f", Enum.Material.Slate)
	P(A, Vector3.new(24, 20, 24), CFrame.new(x, 124, CZ - 6), "#2a2e8f", Enum.Material.Slate)
	P(A, Vector3.new(14, 16, 14), CFrame.new(x, 142, CZ - 6), "#f2b705", Enum.Material.Metal)
end
-- rosacea
local rose = Instance.new("Folder"); rose.Name = "Rosacea"; rose.Parent = A
local glass = { "#e8372c", "#f2b705", "#2f8aff", "#3ccf6a", "#ff7a1a", "#8a4bff" }
for i = 0, 15 do
	local th = i / 16 * math.pi * 2
	local pc = CFrame.new(0, 40, CZ - 5.3) * CFrame.Angles(0, 0, th) * CFrame.new(0, 7.5, 0)
	P(rose, Vector3.new(3.2, 6, 0.6), pc, glass[(i % #glass) + 1], Enum.Material.Neon, { Transparency = 0.15 })
	local pc2 = CFrame.new(0, 40, CZ - 5.3) * CFrame.Angles(0, 0, th + 0.2) * CFrame.new(0, 2.8, 0)
	P(rose, Vector3.new(2.2, 3, 0.6), pc2, glass[((i + 2) % #glass) + 1], Enum.Material.Neon, { Transparency = 0.15 })
end
P(rose, Vector3.new(4, 4, 1), CFrame.new(0, 40, CZ - 5.6), "#f2b705", Enum.Material.Metal).Shape = Enum.PartType.Ball
for _, x in { -40, -20, 20, 40 } do
	P(A, Vector3.new(8, 20, 0.6), CFrame.new(x, 24, CZ - 5.4), "#2f8aff", Enum.Material.Neon, { Transparency = 0.25 })
	P(A, Vector3.new(8.8, 21, 0.4), CFrame.new(x, 24, CZ - 5.3), "#f2b705", Enum.Material.Metal)
end
-- escadaria + tapete
for s = 0, 6 do
	P(A, Vector3.new(26, 1.2, 4), CFrame.new(0, 0.6 + s * 1.2, CZ - 12 - (6 - s) * 4), "#8f8878", Enum.Material.Slate)
end
P(A, Vector3.new(10, 0.2, 30), CFrame.new(0, 0.1, CZ - 28), "#9b1f2d", Enum.Material.Fabric)
-- bandeiras
for i = 0, 7 do
	local th = (i / 8) * math.pi * 2 + 0.2
	local base = CFrame.Angles(0, th, 0) * CFrame.new(0, 0, -R + 2)
	P(A, Vector3.new(4, 12, 0.3), base * CFrame.new(0, 12.5, 0), "#1e2b66", Enum.Material.Fabric)
	P(A, Vector3.new(1.6, 1.6, 0.4), base * CFrame.new(0, 14, 0.1) * CFrame.Angles(0, 0, math.rad(45)), "#f2b705", Enum.Material.Neon)
end
-- dummies de treino (pontos de interesse)
for _, x in { -30, 30 } do
	P(A, Vector3.new(1.2, 5, 1.2), CFrame.new(x, 2.5, -24), "#7a5230", Enum.Material.Wood)
	P(A, Vector3.new(1.8, 2.2, 1.8), CFrame.new(x, 5.2, -24), "#b8864b", Enum.Material.Wood)
end

------------------------------------------------------------------ detritos e rachaduras (escondidos)
local D = Instance.new("Folder"); D.Name = "Debris"; D.Parent = A
local rnd = Random.new(11)
for i = 1, 70 do
	local s = rnd:NextNumber(1.2, 3.4)
	local p = P(D, Vector3.new(s, s * rnd:NextNumber(0.5, 1.1), s * rnd:NextNumber(0.7, 1.3)), CFrame.new(0, -60, 0), ({ "#8a8272", "#6d675c", "#a49a85", "#c9b48a" })[rnd:NextInteger(1, 4)], Enum.Material.Slate)
	p.Name = "Chunk" .. i
end
local K = Instance.new("Folder"); K.Name = "Cracks"; K.Parent = A
for i = 1, 16 do
	local th = (i / 16) * math.pi * 2
	local len = 8
	local cf = CFrame.Angles(0, th, 0) * CFrame.new(0, 0.09, -9) * CFrame.Angles(0, rnd:NextNumber(-0.3, 0.3), 0)
	local c = P(K, Vector3.new(0.9, 0.05, len), cf, "#1b1510", Enum.Material.Slate, { Transparency = 1 })
	c.Name = "RadialCrack"
	local g = P(K, Vector3.new(0.3, 0.04, len * 0.9), cf * CFrame.new(0, 0.03, 0), "#ffcf4a", Enum.Material.Neon, { Transparency = 1 })
	g.Name = "RadialGlow"
end
for i = 1, 24 do
	local th = (i / 24) * math.pi * 2
	local cf = CFrame.Angles(0, th, 0) * CFrame.new(0, 0.09, -8.2) * CFrame.Angles(0, math.pi / 2, 0)
	local c = P(K, Vector3.new(0.8, 0.05, 2.2), cf, "#1b1510", Enum.Material.Slate, { Transparency = 1 })
	c.Name = "RingCrack"
	local g = P(K, Vector3.new(0.25, 0.04, 2.0), cf * CFrame.new(0, 0.03, 0), "#ffcf4a", Enum.Material.Neon, { Transparency = 1 })
	g.Name = "RingGlow"
end

------------------------------------------------------------------ SALA ESCURA (x = 600)
local RM = fresh("Room")
local OX = 600
P(RM, Vector3.new(26, 1, 40), CFrame.new(OX, -0.5, 0), "#4a4640", Enum.Material.Slate)
P(RM, Vector3.new(26, 1, 40), CFrame.new(OX, 15, 0), "#2a2723", Enum.Material.Slate)
P(RM, Vector3.new(1.5, 15, 40), CFrame.new(OX - 13, 7.5, 0), "#5a554c", Enum.Material.Brick)
P(RM, Vector3.new(1.5, 15, 40), CFrame.new(OX + 13, 7.5, 0), "#5a554c", Enum.Material.Brick)
P(RM, Vector3.new(26, 15, 1.5), CFrame.new(OX, 7.5, 20), "#5a554c", Enum.Material.Brick)
P(RM, Vector3.new(26, 15, 1.5), CFrame.new(OX, 7.5, -20), "#5a554c", Enum.Material.Brick)
local door = P(RM, Vector3.new(7, 11, 1), CFrame.new(OX, 5.5, -19.2), "#3a2618", Enum.Material.Wood)
door.Name = "Door"
P(RM, Vector3.new(7.6, 0.5, 1.2), CFrame.new(OX, 11.3, -19.2), "#f2b705", Enum.Material.Metal)
-- pedestal e estatua (modelo da estatua e feito pelo Show/Actors)
P(RM, Vector3.new(7, 1.4, 7), CFrame.new(OX, 0.7, 14), "#6a655c", Enum.Material.Slate).Name = "Pedestal"
for _, z in { -12, 4, 14 } do
	for _, sx in { -1, 1 } do
		local t = P(RM, Vector3.new(0.8, 2.2, 0.8), CFrame.new(OX + sx * 11.8, 8, z), "#ffb347", Enum.Material.Neon)
		light(t, "#ff8a2a", 2.2, 22, true)
		local f = Instance.new("Fire"); f.Size = 5; f.Heat = 6; f.Color = C("#ffb347"); f.SecondaryColor = C("#d1470f"); f.Parent = t
		P(RM, Vector3.new(1.2, 0.5, 1.2), CFrame.new(OX + sx * 11.8, 6.7, z), "#2b2b2b", Enum.Material.Metal)
	end
end

return "world built: " .. #A:GetChildren() .. " arena parts, " .. #RM:GetChildren() .. " room parts"
