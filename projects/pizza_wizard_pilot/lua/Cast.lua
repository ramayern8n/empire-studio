-- Cast: elenco do piloto (Brian canonico + rival + diretor + alunos)
local ES = require(script.Parent:WaitForChild("ES"))
local Cast = {}

local NAVY, GOLD, CREAM = "#1e2b66", "#f2b705", "#fff1d6"
local function uni(torso)
	return { torso = torso or NAVY, sleeve = torso or NAVY, cuff = CREAM, legs = "#1a2147", shoes = "#4b3226", trim = GOLD }
end

Cast.spec = {
	brian = { name = "Brian", skin = "#ffa966", face = "calm",
		outfit = { torso = "#521179", sleeve = "#521179", cuff = "#fdf4e8", legs = "#343337", shoes = "#fbf3e6", trim = "#fcaa00" },
		hair = "cap", hairColor = "#85482a" },
	kyle = { name = "Kyle", skin = "#f0c19c", face = "smug", outfit = uni("#8a1f2d"), hair = "swoop", hairColor = "#e8c35a" },
	headmaster = { name = "Headmaster", skin = "#f0c8a0", face = "stoicFocus",
		outfit = { torso = "#2a2e8f", sleeve = "#2a2e8f", cuff = GOLD, legs = "#2a2e8f", shoes = "#2a2e8f", trim = GOLD },
		hair = "wizard", hairColor = "#f4f4f4", robe = true },
}

local SKINS = { "#ffd1a6", "#e8b48a", "#c68642", "#8d5524", "#f0c19c", "#a9744f", "#ffdbac", "#d79a6b", "#6b4423" }
local HAIRS = { "short", "swoop", "bun", "long", "afro", "pigtails", "short", "bun", "swoop" }
local HCOL = { "#2b1b12", "#85482a", "#e8c35a", "#c1442e", "#1a1a1a", "#f58ab0", "#4a6fa5", "#6b3fa0", "#d9d9d9" }
for i = 1, 9 do
	Cast.spec["student" .. i] = { name = "Student" .. i, skin = SKINS[i], face = (i % 2 == 0) and "worried" or "confident",
		outfit = uni(), hair = HAIRS[i], hairColor = HCOL[i] }
end

function Cast.make(key, cf, parent)
	local s = Cast.spec[key]
	local rig = ES.newRig(s)
	ES.uniform(rig, s)
	ES.hair(rig, s.hair, s.hairColor)
	if key == "brian" then
		local ut = rig.UpperTorso
		local patch = ES.block(rig, ut, Vector3.new(0.55, 0.55, 0.06), CFrame.new(-0.5, 0.35, -0.55), Color3.fromHex("#fff1d6"))
		ES.letters(patch, Enum.NormalId.Front, "ES", Color3.fromHex("#521179"))
	end
	if s.robe then
		local lt = rig.LowerTorso
		ES.block(rig, lt, Vector3.new(2.5, 2.9, 1.7), CFrame.new(0, -1.15, 0), Color3.fromHex("#2a2e8f"), Enum.Material.Fabric)
		ES.block(rig, lt, Vector3.new(2.55, 0.25, 1.75), CFrame.new(0, -2.55, 0), Color3.fromHex(GOLD))
	end
	rig.Parent = parent or workspace
	rig:PivotTo(cf)
	return rig
end

return Cast
