-- ES: Empire Studios R15 toolkit (ModuleScript em ReplicatedStorage)
-- elenco R15 com identidade do cast.json, roupas por parte colorida + acessorios soldados,
-- cabelo procedural, rosto por decal (faces canonicas enviadas), poses por C0 de Motor6D.
local Players = game:GetService("Players")
local TweenService = game:GetService("TweenService")
local Faces = require(script.Parent:WaitForChild("Faces"))

local ES = {}
ES.Faces = Faces

local function C(hex)
	return Color3.fromHex(hex)
end
ES.C = C

local function mk(parent, props, cls)
	local p = Instance.new(cls or "Part")
	if p:IsA("BasePart") then
		p.Anchored = false
		p.CanCollide = false
		p.CanTouch = false
		p.CanQuery = false
		p.Massless = true
		p.TopSurface = Enum.SurfaceType.Smooth
		p.BottomSurface = Enum.SurfaceType.Smooth
		p.Material = Enum.Material.SmoothPlastic
	end
	for k, v in props do
		p[k] = v
	end
	p.Parent = parent
	return p
end
ES.mk = mk

-- solda `p` em `base` com deslocamento `off` (CFrame no espaco de base)
local function attach(base, p, off)
	p.CFrame = base.CFrame * off
	local w = Instance.new("WeldConstraint")
	w.Part0 = base
	w.Part1 = p
	w.Parent = p
	return p
end
ES.attach = attach

local function block(rig, base, size, off, color, mat, shape)
	local p = mk(rig, { Size = size, Color = color, Material = mat or Enum.Material.SmoothPlastic })
	if shape then
		p.Shape = shape
	end
	return attach(base, p, off)
end
ES.block = block

local function letters(part, face, text, color, ts)
	local g = Instance.new("SurfaceGui")
	g.Face = face
	g.SizingMode = Enum.SurfaceGuiSizingMode.PixelsPerStud
	g.PixelsPerStud = 120
	g.LightInfluence = 0
	g.Parent = part
	local t = Instance.new("TextLabel")
	t.Size = UDim2.fromScale(1, 1)
	t.BackgroundTransparency = 1
	t.Text = text
	t.TextColor3 = color
	t.Font = Enum.Font.FredokaOne
	t.TextScaled = true
	t.Parent = g
	return g
end
ES.letters = letters

local JOINTS = {
	"Root", "Waist", "Neck",
	"RightShoulder", "RightElbow", "RightWrist",
	"LeftShoulder", "LeftElbow", "LeftWrist",
	"RightHip", "RightKnee", "RightAnkle",
	"LeftHip", "LeftKnee", "LeftAnkle",
}

function ES.joint(rig, name)
	for _, d in rig:GetDescendants() do
		if d:IsA("Motor6D") and d.Name == name then
			return d
		end
	end
end

-- cria o rig R15 pelado e pinta as partes
function ES.newRig(spec)
	local desc = Instance.new("HumanoidDescription")
	local rig = Players:CreateHumanoidModelFromDescription(desc, Enum.HumanoidRigType.R15)
	rig.Name = spec.name
	for _, c in rig:GetChildren() do
		if c:IsA("BodyColors") or c:IsA("Shirt") or c:IsA("Pants") or c:IsA("ShirtGraphic") or c:IsA("Accessory") or c:IsA("CharacterMesh") then
			c:Destroy()
		end
	end
	local o = spec.outfit
	local skin = C(spec.skin)
	local colors = {
		Head = skin,
		UpperTorso = C(o.torso), LowerTorso = C(o.torso),
		LeftUpperArm = C(o.sleeve), RightUpperArm = C(o.sleeve),
		LeftLowerArm = C(o.sleeve), RightLowerArm = C(o.sleeve),
		LeftHand = skin, RightHand = skin,
		LeftUpperLeg = C(o.legs), RightUpperLeg = C(o.legs),
		LeftLowerLeg = C(o.legs), RightLowerLeg = C(o.legs),
		LeftFoot = C(o.shoes), RightFoot = C(o.shoes),
	}
	if o.shortSleeves then
		colors.LeftLowerArm = skin
		colors.RightLowerArm = skin
	end
	for _, p in rig:GetChildren() do
		if p:IsA("BasePart") and colors[p.Name] then
			p.Color = colors[p.Name]
			p.Material = (p.Name == "Head" or p.Name:find("Hand")) and Enum.Material.SmoothPlastic or Enum.Material.Fabric
		end
	end
	local hum = rig:FindFirstChildOfClass("Humanoid")
	hum.DisplayDistanceType = Enum.HumanoidDisplayDistanceType.None
	hum.HealthDisplayType = Enum.HumanoidHealthDisplayType.AlwaysOff
	-- guarda o C0 original de cada junta para poses relativas
	for _, jn in JOINTS do
		local j = ES.joint(rig, jn)
		if j then
			j:SetAttribute("C0orig", j.C0)
		end
	end
	local hd = rig.Head:FindFirstChildOfClass("Decal")
	if not hd then
		hd = Instance.new("Decal")
		hd.Name = "face"
		hd.Face = Enum.NormalId.Front
		hd.Parent = rig.Head
	end
	hd.Texture = Faces[spec.face or "calm"] or hd.Texture
	rig:SetAttribute("face", spec.face or "calm")
	rig:SetAttribute("scale", spec.scale or 1)
	rig.HumanoidRootPart.Anchored = true
	return rig
end

function ES.setFace(rig, name)
	local hd = rig.Head:FindFirstChildOfClass("Decal")
	local t = Faces[name]
	if hd and t then
		hd.Texture = t
	end
end

-- uniforme escolar: colarinho, botoes, cinto, punhos, ombreiras
function ES.uniform(rig, spec)
	local o = spec.outfit
	local gold = C(o.trim or "#f2b705")
	local ut, lt = rig.UpperTorso, rig.LowerTorso
	local th = ut.Size.Y
	block(rig, ut, Vector3.new(1.5, 0.28, 0.2), CFrame.new(0, th / 2 - 0.12, -0.52), gold, Enum.Material.SmoothPlastic)
	block(rig, ut, Vector3.new(0.9, 0.26, 0.2), CFrame.new(0, th / 2 - 0.1, 0.5), gold)
	for i = 0, 2 do
		block(rig, ut, Vector3.new(0.2, 0.2, 0.1), CFrame.new(0, 0.4 - i * 0.42, -0.53), gold, Enum.Material.SmoothPlastic, Enum.PartType.Ball)
	end
	block(rig, ut, Vector3.new(0.08, th, 0.1), CFrame.new(0, 0, -0.52), gold)
	block(rig, lt, Vector3.new(lt.Size.X + 0.06, 0.26, lt.Size.Z + 0.06), CFrame.new(0, 0.05, 0), gold)
	for _, side in { "Left", "Right" } do
		local sgn = side == "Left" and -1 or 1
		block(rig, ut, Vector3.new(0.5, 0.5, 0.5), CFrame.new(sgn * (ut.Size.X / 2 + 0.05), th / 2 - 0.1, 0), gold, Enum.Material.SmoothPlastic, Enum.PartType.Ball)
		local la = rig[side .. "LowerArm"]
		block(rig, la, Vector3.new(la.Size.X + 0.08, 0.28, la.Size.Z + 0.08), CFrame.new(0, -la.Size.Y / 2 + 0.2, 0), C(o.cuff or "#fff1d6"))
		local ua = rig[side .. "UpperArm"]
		block(rig, ua, Vector3.new(ua.Size.X + 0.06, 0.12, ua.Size.Z + 0.06), CFrame.new(0, -0.1, 0), gold)
	end
	for _, side in { "Left", "Right" } do
		local ll = rig[side .. "LowerLeg"]
		block(rig, ll, Vector3.new(ll.Size.X + 0.06, 0.14, ll.Size.Z + 0.06), CFrame.new(0, 0.1, 0), gold)
	end
end

local HAIR = {}

function HAIR.short(rig, h, col)
	block(rig, h, Vector3.new(1.32, 0.46, 1.32), CFrame.new(0, 0.58, 0.02), col)
	block(rig, h, Vector3.new(1.3, 0.8, 0.34), CFrame.new(0, 0.2, 0.55), col)
	block(rig, h, Vector3.new(0.18, 0.5, 1.2), CFrame.new(0.64, 0.25, 0.05), col)
	block(rig, h, Vector3.new(0.18, 0.5, 1.2), CFrame.new(-0.64, 0.25, 0.05), col)
end
function HAIR.swoop(rig, h, col)
	HAIR.short(rig, h, col)
	local w = block(rig, h, Vector3.new(1.0, 0.32, 0.5), CFrame.new(-0.2, 0.52, -0.6) * CFrame.Angles(math.rad(-12), 0, math.rad(10)), col)
end
function HAIR.bun(rig, h, col)
	HAIR.short(rig, h, col)
	block(rig, h, Vector3.new(0.7, 0.7, 0.7), CFrame.new(0, 1.0, 0.1), col, Enum.Material.SmoothPlastic, Enum.PartType.Ball)
end
function HAIR.long(rig, h, col)
	HAIR.short(rig, h, col)
	block(rig, h, Vector3.new(1.4, 2.2, 0.4), CFrame.new(0, -0.55, 0.6), col)
	block(rig, h, Vector3.new(0.25, 1.6, 0.9), CFrame.new(0.7, -0.2, 0.2), col)
	block(rig, h, Vector3.new(0.25, 1.6, 0.9), CFrame.new(-0.7, -0.2, 0.2), col)
end
function HAIR.afro(rig, h, col)
	block(rig, h, Vector3.new(1.95, 1.7, 1.95), CFrame.new(0, 0.35, 0.18), col, Enum.Material.SmoothPlastic, Enum.PartType.Ball)
end
function HAIR.pigtails(rig, h, col)
	HAIR.short(rig, h, col)
	for _, sgn in { -1, 1 } do
		block(rig, h, Vector3.new(0.45, 1.2, 0.45), CFrame.new(sgn * 0.85, -0.2, 0.25), col)
		block(rig, h, Vector3.new(0.3, 0.3, 0.3), CFrame.new(sgn * 0.85, 0.5, 0.25), C("#f2b705"), Enum.Material.SmoothPlastic, Enum.PartType.Ball)
	end
end
function HAIR.wizard(rig, h, col)
	HAIR.long(rig, h, col)
	-- barba e sobrancelhas
	block(rig, h, Vector3.new(1.0, 1.1, 0.4), CFrame.new(0, -0.7, -0.52), col)
	block(rig, h, Vector3.new(0.7, 0.9, 0.4), CFrame.new(0, -1.5, -0.45), col)
	block(rig, h, Vector3.new(0.5, 0.16, 0.2), CFrame.new(-0.3, 0.2, -0.62), col)
	block(rig, h, Vector3.new(0.5, 0.16, 0.2), CFrame.new(0.3, 0.2, -0.62), col)
	-- chapeu de mago em degraus
	local hat = C("#2a2e8f")
	block(rig, h, Vector3.new(0.14, 2.6, 2.6), CFrame.new(0, 0.7, 0) * CFrame.Angles(0, 0, math.rad(90)), hat, Enum.Material.Fabric, Enum.PartType.Cylinder) -- disco da aba (eixo X = espessura)
	block(rig, h, Vector3.new(1.6, 0.8, 1.6), CFrame.new(0, 1.15, 0), hat, Enum.Material.Fabric)
	block(rig, h, Vector3.new(1.2, 0.8, 1.2), CFrame.new(0, 1.9, 0.05) * CFrame.Angles(math.rad(8), 0, 0), hat, Enum.Material.Fabric)
	block(rig, h, Vector3.new(0.8, 0.8, 0.8), CFrame.new(0, 2.6, 0.2) * CFrame.Angles(math.rad(18), 0, 0), hat, Enum.Material.Fabric)
	block(rig, h, Vector3.new(0.4, 0.7, 0.4), CFrame.new(0, 3.25, 0.4) * CFrame.Angles(math.rad(30), 0, 0), hat, Enum.Material.Fabric)
	block(rig, h, Vector3.new(1.65, 0.2, 1.65), CFrame.new(0, 0.82, 0), C("#f2b705"))
end
-- boné roxo virado para tras (canonico do Brian): ES dourado atras
function HAIR.cap(rig, h, col, capcol)
	capcol = capcol or C("#521179")
	block(rig, h, Vector3.new(1.28, 0.22, 0.22), CFrame.new(0, 0.42, -0.62), col)
	block(rig, h, Vector3.new(0.2, 0.55, 1.1), CFrame.new(0.64, 0.12, 0.1), col)
	block(rig, h, Vector3.new(0.2, 0.55, 1.1), CFrame.new(-0.64, 0.12, 0.1), col)
	block(rig, h, Vector3.new(1.3, 0.5, 0.3), CFrame.new(0, 0.12, 0.58), col)
	local crown = block(rig, h, Vector3.new(1.36, 0.62, 1.36), CFrame.new(0, 0.7, 0.04), capcol, Enum.Material.Fabric)
	block(rig, h, Vector3.new(1.0, 0.16, 0.8), CFrame.new(0, 0.5, 0.95), capcol, Enum.Material.Fabric) -- aba virada para tras
	crown.Name = "capCrown"
	letters(crown, Enum.NormalId.Back, "ES", C("#fcaa00"))
	letters(crown, Enum.NormalId.Front, "ES", C("#fcaa00"))
end

function ES.hair(rig, style, hex, extra)
	local fn = HAIR[style] or HAIR.short
	fn(rig, rig.Head, C(hex), extra)
end

-- pinta qualquer modelo de pedra (estatua)
function ES.stonify(model)
	for _, d in model:GetDescendants() do
		if d:IsA("BasePart") and d.Name ~= "Head" then
			d.Material = Enum.Material.Slate
			local v = (d.Color.R + d.Color.G + d.Color.B) / 3
			d.Color = Color3.fromRGB(110 + v * 40, 115 + v * 40, 125 + v * 40)
		elseif d:IsA("BasePart") then
			d.Material = Enum.Material.Slate
			d.Color = Color3.fromRGB(140, 145, 155)
		end
		if d:IsA("SurfaceGui") then
			d.Enabled = false
		end
	end
end

-- poses: tabela juntaNome -> Vector3 (graus XYZ) relativo ao C0 original
function ES.pose(rig, p, dur, style, dir)
	local info = TweenInfo.new(dur or 0, style or Enum.EasingStyle.Sine, dir or Enum.EasingDirection.InOut)
	for _, jn in JOINTS do
		local j = ES.joint(rig, jn)
		if j then
			local orig = j:GetAttribute("C0orig")
			local a = p[jn]
			local target = a and (orig * CFrame.fromEulerAnglesXYZ(math.rad(a.X), math.rad(a.Y), math.rad(a.Z))) or nil
			if target then
				if (dur or 0) <= 0 then
					j.C0 = target
				else
					TweenService:Create(j, info, { C0 = target }):Play()
				end
			end
		end
	end
end

function ES.neutral(rig, dur)
	local p = {}
	for _, jn in JOINTS do
		p[jn] = Vector3.zero
	end
	ES.pose(rig, p, dur)
end

return ES
