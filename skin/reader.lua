local starts = {0, 1557, 3114, 4671, 6228, 7785, 9342, 10899, 12456, 14013, 15570, 17127, 18684, 20241, 21798, 23355, 24912, 26469}
local width, limit, position, target, page
local pixels = {}

local function clamp(value)
    return math.max(0, math.min(limit, value))
end

local boxes = {}
local ticks = 0

local function clearHint()
    ticks = 0
    SKIN:Bang('!HideMeter','Selection')
    SKIN:Bang('!HideMeter','SelectedWord')
    SKIN:Bang('!ShowMeter','Title')
    SKIN:Bang('!Redraw')
end

local originY, originPosition
local trackTop = 50
local travel, thumbSize, grab
local function thumbTop()
    return trackTop + math.floor(position * travel / limit + 0.5)
end

local function seek(y)
    target = clamp(math.floor((y - grab - trackTop) * limit / travel + 0.5))
end

function Initialize()
    for line in io.lines(SKIN:GetVariable('@') .. 'boxes.txt') do
        local box = {}
        for value in line:gmatch('%S+') do
            table.insert(box,tonumber(value))
        end
        table.insert(boxes,box)
    end
    width = tonumber(SKIN:GetVariable('Width'))
    for i, start in ipairs(starts) do
        pixels[i] = math.floor(start * width / 1100 + 0.5)
    end
    limit = math.floor(28026 * width / 1100 + 0.5) - math.floor(width * 1.41 + 0.5)
    local track = math.floor(width * 1.41 + 0.5) - 12
    thumbSize = math.max(40, math.floor(track * (track+12) / (limit+track+12) + 0.5))
    travel = track - thumbSize
    SKIN:Bang('!SetOption','Thumb','Shape','Rectangle 0,0,10,' .. thumbSize .. ',5 | Fill Color 39,111,174 | StrokeWidth 0')
    SKIN:Bang('!UpdateMeter','Thumb')
    page = tonumber(SKIN:GetVariable('Page'))
    local saved = tonumber(SKIN:GetVariable('Offset', tostring(starts[page])))
    target = clamp(math.floor(saved * width / 1100 + 0.5))
    position = nil
end

function Scroll(direction)
    target = clamp(target + direction * math.floor(width * 0.09 + 0.5))
end

local function save()
    SKIN:Bang('!WriteKeyValue', 'Variables', 'Offset', tostring(math.floor(target * 1100 / width + 0.5)))
    SKIN:Bang('!WriteKeyValue', 'Variables', 'Page', tostring(page))
end

function Move(step, zoom)
    if zoom ~= 0 then
        save()
        local size = math.max(495, math.min(880, width + zoom))
        SKIN:Bang('!WriteKeyValue', 'Variables', 'Width', tostring(size))
        SKIN:Bang('!Refresh')
        return
    end
    local index = math.max(1, math.min(#starts, page + step))
    target = clamp(pixels[index])
end

function Update()
    if grab then
        SKIN:Bang('!UpdateMeasure','DragY')
        local measure = SKIN:GetMeasure('DragY')
        local pointer = measure and measure:GetValue() or 0
        if pointer == 0 then
            grab = nil
            if not grab and position == target then save() end
        else
            local y = pointer - 1000000 - tonumber(SKIN:GetVariable('CURRENTCONFIGY'))
            if not originY then originY = y end
            if originPosition and math.abs(y - originY) <= 2 then target = originPosition else seek(y) end
        end
    end
    if ticks > 0 then
        ticks = ticks - 1
        if ticks == 0 or position ~= target then clearHint() end
    end
    if position == target then return position end
    if not position or grab then
        position = target
    else
        local distance = target - position
        local delta = math.ceil(math.abs(distance) * 0.21)
        position = position + (distance > 0 and delta or -delta)
    end
    SKIN:Bang('!MoveMeter',tostring(width-14),tostring(thumbTop()),'Thumb')
    local current = 1
    for i, top in ipairs(pixels) do
        if position >= math.min(limit, top) then current = i end
        SKIN:Bang('!MoveMeter', '0', tostring(top - position), 'Strip' .. i)
    end
    if current ~= page then
        page = current
        SKIN:Bang('!SetVariable', 'Page', tostring(page))
        SKIN:Bang('!UpdateMeter', 'Count')
    end
    SKIN:Bang('!Redraw')
    if not grab and position == target then save() end
    return position
end

local function highlight(index)
    local box = boxes[index]
    local scale = width/1100
    local top = math.max(45,44+box[2]*scale-position)
    local bottom = math.min(43+width*1.41,44+box[4]*scale-position)
    local rect = string.format('Rectangle %d,%d,%d,%d,4',box[1]*scale+1,top,(box[3]-box[1])*scale-2,math.max(1,bottom-top))
    SKIN:Bang('!SetOption','Selection','Shape',rect .. ' | Fill Color 255,197,45,86 | Stroke Color 223,133,0,245 | StrokeWidth 2')
    SKIN:Bang('!SetOption','SelectedWord','Text','#Hint' .. index .. '#')
    SKIN:Bang('!HideMeter','Title')
    for _, meter in ipairs({'SelectedWord','Selection'}) do
        SKIN:Bang('!ShowMeter',meter)
        SKIN:Bang('!UpdateMeter',meter)
    end
    ticks = 145
    SKIN:Bang('!Redraw')
end

function FindWord(index)
    local box = boxes[index]
    if not box then return end
    grab = nil
    clearHint()
    target = clamp(math.floor((box[2]+box[4])*width/2200-width*0.705+0.5))
    position = nil
    Update()
    highlight(index)
    ticks = 300
end

function Speak(x,y)
    if position and x >= width-18 and y >= 44 then
        if ticks > 0 then clearHint() end
        local relative = y - thumbTop()
        grab = relative >= 0 and relative < thumbSize and relative or thumbSize/2
        originY = y
        originPosition = relative >= 0 and relative < thumbSize and position or nil
        if not originPosition then seek(y) end
        return
    end
    if y < 44 or not position then return end
    local scale = width/1100
    local px = math.floor(x/scale)
    local py = math.floor((position+y-44)/scale)
    target = position
    if ticks > 0 then clearHint() end
    for index, box in ipairs(boxes) do
        if px >= box[1] and px < box[3] and py >= box[2] and py < box[4] then
            highlight(index)
            break
        end
    end
    local file = io.open(SKIN:GetVariable('@') .. 'click.txt','w')
    if file then
        file:write(string.format('%d %d 1',px,py))
        file:close()
    end
end
