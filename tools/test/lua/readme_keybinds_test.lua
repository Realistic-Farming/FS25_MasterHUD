-- README keybind table must match the default bindings declared in modDesc.xml.
-- Static doc bar: README.md and modDesc.xml come in through the runner's --!read.
--
--!read: README.md, modDesc.xml

local modDesc = READ_FILES["modDesc.xml"]
local readme  = READ_FILES["README.md"]
T.ok("modDesc.xml read", modDesc ~= nil)
T.ok("README.md read", readme ~= nil)
if modDesc == nil or readme == nil then return end

local KEY_NAMES = { KEY_rshift = "Right Shift", KEY_lshift = "Left Shift",
  KEY_lctrl = "Left Ctrl", KEY_rctrl = "Right Ctrl" }

-- action -> default input string from modDesc (nil when unbound)
local function defaultInput(action)
  local block = modDesc:match('<actionBinding action="' .. action .. '">(.-)</actionBinding>')
  if block == nil then return nil end
  return block:match('input="([^"]+)"')
end

-- "KEY_rshift KEY_g" -> "Right Shift + G"
local function pretty(input)
  local parts = {}
  for k in input:gmatch("%S+") do
    parts[#parts + 1] = KEY_NAMES[k] or k:gsub("^KEY_", ""):upper()
  end
  return table.concat(parts, " + ")
end

-- The README row for an action: the line carrying its `(`ACTION`)` tag.
local function readmeRow(action)
  for line in readme:gmatch("[^\r\n]+") do
    if line:sub(1, 1) == "|" and line:find("`" .. action .. "`", 1, true) then return line end
  end
  return nil
end

for _, action in ipairs({ "MH_TOGGLE_ALL_HUDS", "MH_EDIT_HUDS" }) do
  local input = defaultInput(action)
  T.ok(action .. " has a default binding in modDesc", input ~= nil)
  local row = readmeRow(action)
  T.ok(action .. " has a README row", row ~= nil)
  if input ~= nil and row ~= nil then
    local want = pretty(input)
    T.ok(action .. " README row names the default key '" .. want .. "'",
      row:match("^|%s*`([^`]+)`%s*|") == want)
  end
end
