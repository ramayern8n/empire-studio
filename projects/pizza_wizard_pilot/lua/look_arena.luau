local L = game:GetService("Lighting")
local function C(h) return Color3.fromHex(h) end
L.ClockTime = 16.9
L.GeographicLatitude = 30
L.Brightness = 2.4
L.Ambient = C("#3a3550")
L.OutdoorAmbient = C("#6a5a6e")
L.ColorShift_Top = C("#ffd9a0")
L.EnvironmentDiffuseScale = 0.8
L.EnvironmentSpecularScale = 0.8
L.ExposureCompensation = 0.1
L.ShadowSoftness = 0.25
local function fx(cls, props)
	local o = L:FindFirstChildOfClass(cls) or Instance.new(cls)
	for k, v in props do o[k] = v end
	o.Parent = L
	return o
end
fx("Atmosphere", { Density = 0.28, Offset = 0.15, Color = C("#ffc890"), Decay = C("#a8624a"), Glare = 0.5, Haze = 1.2 })
fx("BloomEffect", { Intensity = 0.55, Size = 30, Threshold = 1.0 })
fx("DepthOfFieldEffect", { FarIntensity = 0.3, NearIntensity = 0, FocusDistance = 16, InFocusRadius = 12 })
fx("ColorCorrectionEffect", { Saturation = 0.12, Contrast = 0.1, Brightness = 0, TintColor = C("#fff0e0") })
fx("SunRaysEffect", { Intensity = 0.1, Spread = 0.9 })
return "look ok; tech=" .. tostring(pcall(function() return L.Technology end))
