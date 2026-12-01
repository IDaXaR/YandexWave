local addonName = "YandexWave"
YandexWaveDB = YandexWaveDB or { minimapAngle = 195, volume = 80 }

-- 1. Микро-маячок связи с фоновым плеером (привязан к физическому углу 0,0 монитора)
local bridge = CreateFrame("Frame", "YandexWaveBridge", WorldFrame)
bridge:SetPoint("TOPLEFT", WorldFrame, "TOPLEFT", 0, 0)
bridge:SetFrameStrata("TOOLTIP")
bridge:SetFrameLevel(10000)
bridge:Show()

local p1 = bridge:CreateTexture(nil, "OVERLAY", nil, 7)
p1:SetColorTexture(0, 0, 0, 1)

local p2 = bridge:CreateTexture(nil, "OVERLAY", nil, 7)
p2:SetColorTexture(0, 0, 0, 1)

local p3 = bridge:CreateTexture(nil, "OVERLAY", nil, 7)
p3:SetColorTexture(0, 0, 0, 1)

local p4 = bridge:CreateTexture(nil, "OVERLAY", nil, 7)
p4:SetColorTexture(0, 0, 0, 1)

local function UpdateBridgeScale()
    local physW, _ = GetPhysicalScreenSize()
    local wfW = WorldFrame:GetWidth()
    local ratio = (wfW > 0) and (physW / wfW) or 1

    local bw = 5 / ratio
    local bh = 3 / ratio
    bridge:SetSize(bw * 4, bh)

    for i, tex in ipairs({p1, p2, p3, p4}) do
        tex:ClearAllPoints()
        tex:SetSize(bw, bh)
        tex:SetPoint("TOPLEFT", bridge, "TOPLEFT", (i - 1) * bw, 0)
    end
end

local function EncodeNumber(val)
    val = math.max(0, math.min(65535, math.floor(val + 0.5)))
    return math.floor(val / 256) / 255, (val % 256) / 255
end

-- Команды: 0=нет, 1=Плей, 2=Пауза, 3=Стоп, 4=След. трек, 5=Пред. трек, 6=Окно входа
local currentCmd = 0
local isDragging = false

local function SendCmd(id)
    currentCmd = id
    C_Timer.After(0.25, function()
        currentCmd = 0
    end)
end

-- 2. Нативное окно плеера в стиле WoW с блоком под Исполнителя и Трек
local frame = CreateFrame("Frame", "YandexWaveFrame", UIParent, "BackdropTemplate")
frame:SetSize(310, 175)
frame:SetPoint("CENTER")
frame:SetMovable(true)
frame:SetClampedToScreen(true)
frame:EnableMouse(true)
frame:RegisterForDrag("LeftButton")

frame:SetScript("OnDragStart", function(self)
    isDragging = true
    self:StartMoving()
end)
frame:SetScript("OnDragStop", function(self)
    self:StopMovingOrSizing()
    isDragging = false
end)
frame:Hide()

frame:SetBackdrop({
    bgFile = "Interface\\DialogFrame\\UI-DialogBox-Background",
    edgeFile = "Interface\\DialogFrame\\UI-DialogBox-Border",
    tile = true, tileSize = 24, edgeSize = 24,
    insets = { left = 6, right = 6, top = 6, bottom = 6 }
})

local title = frame:CreateFontString(nil, "OVERLAY", "GameFontNormal")
title:SetPoint("TOP", 0, -12)
title:SetText("|cffffcc00Яндекс Музыка|r - Моя волна")

local closeBtn = CreateFrame("Button", nil, frame, "UIPanelCloseButton")
closeBtn:SetSize(24, 24)
closeBtn:SetPoint("TOPRIGHT", -3, -3)

-- Внутренняя темная плашка под отображение Исполнителя и Названия трека
local trackBox = CreateFrame("Frame", nil, frame, "BackdropTemplate")
trackBox:SetSize(282, 44)
trackBox:SetPoint("TOP", 0, -32)
trackBox:SetBackdrop({
    bgFile = "Interface\\Buttons\\WHITE8X8",
    edgeFile = "Interface\\Tooltips\\UI-Tooltip-Border",
    tile = true, tileSize = 16, edgeSize = 12,
    insets = { left = 3, right = 3, top = 3, bottom = 3 }
})
trackBox:SetBackdropColor(0.06, 0.06, 0.08, 0.9)
trackBox:SetBackdropBorderColor(0.4, 0.35, 0.2, 0.8)

local trackPlaceholder = trackBox:CreateFontString(nil, "OVERLAY", "GameFontDisableSmall")
trackPlaceholder:SetPoint("CENTER", 0, 0)
trackPlaceholder:SetText("Ожидание запуска потока...")

-- Ряд кнопок управления: [|<<] [Плей] [Пауза] [Стоп] [>>|]
local prevBtn = CreateFrame("Button", nil, frame, "UIPanelButtonTemplate")
prevBtn:SetSize(40, 26)
prevBtn:SetPoint("TOPLEFT", 14, -84)
prevBtn:SetText("|<<")
prevBtn:SetScript("OnClick", function()
    trackPlaceholder:SetText("")
    SendCmd(5)
end)

local playBtn = CreateFrame("Button", nil, frame, "UIPanelButtonTemplate")
playBtn:SetSize(60, 26)
playBtn:SetPoint("LEFT", prevBtn, "RIGHT", 4, 0)
playBtn:SetText("|cff55ff55Плей|r")
playBtn:SetScript("OnClick", function()
    trackPlaceholder:SetText("")
    SendCmd(1)
end)

local pauseBtn = CreateFrame("Button", nil, frame, "UIPanelButtonTemplate")
pauseBtn:SetSize(60, 26)
pauseBtn:SetPoint("LEFT", playBtn, "RIGHT", 4, 0)
pauseBtn:SetText("|cffffcc00Пауза|r")
pauseBtn:SetScript("OnClick", function()
    SendCmd(2)
end)

local stopBtn = CreateFrame("Button", nil, frame, "UIPanelButtonTemplate")
stopBtn:SetSize(56, 26)
stopBtn:SetPoint("LEFT", pauseBtn, "RIGHT", 4, 0)
stopBtn:SetText("|cffff5555Стоп|r")
stopBtn:SetScript("OnClick", function()
    trackPlaceholder:SetText("Воспроизведение остановлено")
    SendCmd(3)
end)

local nextBtn = CreateFrame("Button", nil, frame, "UIPanelButtonTemplate")
nextBtn:SetSize(40, 26)
nextBtn:SetPoint("LEFT", stopBtn, "RIGHT", 4, 0)
nextBtn:SetText(">>|")
nextBtn:SetScript("OnClick", function()
    trackPlaceholder:SetText("")
    SendCmd(4)
end)

-- Ползунок громкости
local volLabel = frame:CreateFontString(nil, "OVERLAY", "GameFontNormalSmall")
volLabel:SetPoint("BOTTOMLEFT", 16, 26)
volLabel:SetText("Громкость: 80%")

local volSlider = CreateFrame("Slider", "YandexWaveVolSlider", frame, "OptionsSliderTemplate")
volSlider:SetWidth(276)
volSlider:SetHeight(14)
volSlider:SetPoint("BOTTOM", 0, 10)
volSlider:SetMinMaxValues(0, 100)
volSlider:SetValueStep(5)
volSlider:SetObeyStepOnDrag(true)
_G[volSlider:GetName() .. "Low"]:SetText("")
_G[volSlider:GetName() .. "High"]:SetText("")
_G[volSlider:GetName() .. "Text"]:SetText("")

volSlider:SetScript("OnValueChanged", function(self, value)
    local vol = math.floor(value + 0.5)
    YandexWaveDB.volume = vol
    volLabel:SetText("Громкость: " .. vol .. "%")
end)

-- Передача команд, громкости и координат плашки трека (trackBox)
bridge:SetScript("OnUpdate", function()
    local volNorm = (YandexWaveDB.volume or 80) / 100
    local showTrackHud = (frame:IsShown() and not isDragging) and 1 or 0

    p1:SetColorTexture(showTrackHud, currentCmd * 0.15, volNorm, 1)
    p2:SetColorTexture(0, 0, 1, 1)

    if showTrackHud == 1 then
        local physW, physH = GetPhysicalScreenSize()
        local wfW, wfH = WorldFrame:GetWidth(), WorldFrame:GetHeight()
        if wfW > 0 and wfH > 0 then
            local scale = trackBox:GetEffectiveScale()
            local ratioX = physW / wfW
            local ratioY = physH / wfH

            local left = ((trackBox:GetLeft() or 0) * scale + 4) * ratioX
            local top = (wfH - ((trackBox:GetTop() or 0) * scale) + 3) * ratioY

            local xH, xL = EncodeNumber(left)
            local yH, yL = EncodeNumber(top)
            p3:SetColorTexture(xH, xL, 0, 1)
            p4:SetColorTexture(yH, yL, 0, 1)
        end
    end
end)

-- 3. Кнопка на миникарте
local minimapBtn = CreateFrame("Button", "YandexWaveMinimapBtn", Minimap)
minimapBtn:SetSize(31, 31)
minimapBtn:SetFrameStrata("MEDIUM")
minimapBtn:SetFrameLevel(8)
minimapBtn:RegisterForClicks("LeftButtonUp", "RightButtonUp")
minimapBtn:RegisterForDrag("RightButton")
minimapBtn:SetHighlightTexture("Interface\\Minimap\\UI-Minimap-ZoomButton-Highlight")

local border = minimapBtn:CreateTexture(nil, "OVERLAY")
border:SetSize(53, 53)
border:SetTexture("Interface\\Minimap\\MiniMap-TrackingBorder")
border:SetPoint("TOPLEFT")

local iconBg = minimapBtn:CreateTexture(nil, "BACKGROUND")
iconBg:SetSize(20, 20)
iconBg:SetPoint("CENTER", 0, 1)
iconBg:SetColorTexture(1.0, 0.8, 0.0, 1)

local mask = minimapBtn:CreateMaskTexture()
mask:SetTexture("Interface\\CharacterFrame\\TempPortraitAlphaMask", "CLAMPTOBLACKADDITIVE", "CLAMPTOBLACKADDITIVE")
mask:SetAllPoints(iconBg)
iconBg:AddMaskTexture(mask)

local soundIcon = minimapBtn:CreateTexture(nil, "ARTWORK")
soundIcon:SetSize(15, 15)
soundIcon:SetPoint("CENTER", 0, 1)
soundIcon:SetTexture("Interface\\Common\\VoiceChat-Speaker")
soundIcon:SetVertexColor(0.1, 0.1, 0.1)

local function UpdateMinimapPosition()
    local angle = math.rad(YandexWaveDB.minimapAngle or 195)
    local radius = 80
    minimapBtn:ClearAllPoints()
    minimapBtn:SetPoint("CENTER", Minimap, "CENTER", math.cos(angle) * radius, math.sin(angle) * radius)
end

minimapBtn:SetScript("OnDragStart", function(self)
    self:SetScript("OnUpdate", function()
        local mx, my = Minimap:GetCenter()
        local cx, cy = GetCursorPosition()
        local scale = Minimap:GetEffectiveScale()
        cx, cy = cx / scale, cy / scale
        YandexWaveDB.minimapAngle = math.deg(math.atan2(cy - my, cx - mx))
        UpdateMinimapPosition()
    end)
end)
minimapBtn:SetScript("OnDragStop", function(self) self:SetScript("OnUpdate", nil) end)

minimapBtn:SetScript("OnEnter", function(self)
    GameTooltip:SetOwner(self, "ANCHOR_LEFT")
    GameTooltip:AddLine("Яндекс Музыка: Моя волна", 1, 0.82, 0)
    GameTooltip:AddLine("ЛКМ: Открыть / закрыть плеер", 1, 1, 1)
    GameTooltip:AddLine("ПКМ (зажать): Переместить кнопку", 0.7, 0.7, 0.7)
    GameTooltip:Show()
end)
minimapBtn:SetScript("OnLeave", function() GameTooltip:Hide() end)

minimapBtn:SetScript("OnClick", function(_, button)
    if button == "LeftButton" then
        if frame:IsShown() then frame:Hide() else frame:Show() end
    end
end)

-- 4. Настройки в Параметры -> Модификации
local optionsPanel = CreateFrame("Frame", "YandexWaveOptions")
optionsPanel.name = "Яндекс Музыка"

local optTitle = optionsPanel:CreateFontString(nil, "ARTWORK", "GameFontNormalLarge")
optTitle:SetPoint("TOPLEFT", 16, -16)
optTitle:SetText("Яндекс Музыка - Моя волна")

local authBtn = CreateFrame("Button", nil, optionsPanel, "UIPanelButtonTemplate")
authBtn:SetSize(220, 28)
authBtn:SetPoint("TOPLEFT", optTitle, "BOTTOMLEFT", 0, -16)
authBtn:SetText("Показать / скрыть окно входа")
authBtn:SetScript("OnClick", function()
    SendCmd(6)
end)

local categoryID
if Settings and Settings.RegisterCanvasLayoutCategory then
    local category = Settings.RegisterCanvasLayoutCategory(optionsPanel, optionsPanel.name)
    Settings.RegisterAddOnCategory(category)
    categoryID = category:GetID()
else
    InterfaceOptions_AddCategory(optionsPanel)
end

local loader = CreateFrame("Frame")
loader:RegisterEvent("PLAYER_LOGIN")
loader:RegisterEvent("UI_SCALE_CHANGED")
loader:RegisterEvent("DISPLAY_SIZE_CHANGED")
loader:SetScript("OnEvent", function(_, event)
    if event == "PLAYER_LOGIN" then
        YandexWaveDB = YandexWaveDB or { minimapAngle = 195, volume = 80 }
        volSlider:SetValue(YandexWaveDB.volume or 80)
        UpdateMinimapPosition()
    end
    UpdateBridgeScale()
end)

SLASH_YANDEXWAVE1 = "/ym"
SLASH_YANDEXWAVE2 = "/wave"
SlashCmdList["YANDEXWAVE"] = function(msg)
    if msg == "login" or msg == "auth" then
        SendCmd(6)
    elseif msg == "config" then
        if Settings and categoryID then Settings.OpenToCategory(categoryID) end
    else
        if frame:IsShown() then frame:Hide() else frame:Show() end
    end
end
