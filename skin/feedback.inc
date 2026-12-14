[Selection]
Meter=Shape
Hidden=1
Shape=Rectangle 0,0,1,1
[SelectedWord]
Meter=String
MeterStyle=Style
X=10
Y=22
W=(#Width#-393)
H=42
StringAlign=LeftCenter
FontSize=17
FontWeight=600
FontColor=255,232,144
ClipString=1
Hidden=1
DynamicVariables=1

[DragY]
Measure=Plugin
Plugin=MemoDrag
UpdateDivider=1
[Rail]
Meter=Shape
X=(#Width#-18)
Y=44
Shape=Rectangle 0,0,18,(Round(#Width#*1.41)) | Fill Color 255,255,255,1 | StrokeWidth 0
Shape2=Rectangle 5,6,8,(Round(#Width#*1.41)-12),4 | Fill Color 219,231,242 | StrokeWidth 0
[Thumb]
Meter=Shape
X=(#Width#-14)
Y=50
Shape=Rectangle 0,0,10,44,5 | Fill Color 39,111,174 | StrokeWidth 0

[Search]
Meter=String
MeterStyle=Style
X=(#Width#-349)
W=66
H=32
Text=搜尋
SolidColor=43,94,143
ToolTipText=搜尋中、英、日詞彙
LeftMouseUpAction=["@PYTHONW@" "#@#find_word.pyw"]
