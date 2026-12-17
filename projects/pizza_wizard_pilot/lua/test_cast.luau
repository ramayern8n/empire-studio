local RS = game:GetService("ReplicatedStorage")
local Cast = require(RS.Cast)
for _, n in {"TestR15","Brian","Kyle","Headmaster"} do local o = workspace:FindFirstChild(n) if o then o:Destroy() end end
Cast.make("brian", CFrame.new(-4, 3.2, 0))
Cast.make("kyle", CFrame.new(0, 3.2, 0))
Cast.make("headmaster", CFrame.new(4.5, 3.2, 0))
return "ok"
