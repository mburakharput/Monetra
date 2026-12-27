import QtQuick
import QtQuick.Controls
import QtQuick.Layouts
import QtQuick.Dialogs as Files

ApplicationWindow {
    id: root
    width: 1536
    height: 980
    minimumWidth: 1100
    minimumHeight: 720
    visible: true
    title: backend.extra.name+" | Dünya Paraları Atlası"
    Component.onCompleted: if(!backend.extra.setup) prefs.open()
    onClosing: function(close) { if(backend.extra.busy) close.accepted=false; else backend.run("stop",{}) }
    color: canvas
    property color canvas: backend.dark ? "#10141f" : "#edf1f7"
    property color sidebar: backend.dark ? "#151b29" : "#f7f9fc"
    property color panel: backend.dark ? "#1a202e" : "#ffffff"
    property color inner: backend.dark ? "#202737" : "#eef2f8"
    property color stroke: backend.dark ? "#303849" : "#d5deeb"
    property color ink: backend.dark ? "#f4f6fc" : "#182435"
    property color muted: backend.dark ? "#a1aec3" : "#627187"
    property color blue: "#2863cf"
    property color green: backend.dark ? "#60cb96" : "#087c52"
    property color gold: "#e6ad5c"
    property string currentPage: "Genel Bakış"
    property string kind: "all"
    property var item: backend.selected
    property var linked: backend.linkedSeries
    property var series: backend.selectedSeries
    property string notice: ""
    property bool isCollection: ["Genel Bakış","Tüm Koleksiyon","Banknotlar","Madeni Paralar"].indexOf(currentPage)>=0
    property bool isListPage: ["Tüm Koleksiyon","Banknotlar","Madeni Paralar"].indexOf(currentPage)>=0
    property bool isAtlas: currentPage === "Dünya Paraları Atlası"
    palette.placeholderText: muted
    palette.window: canvas
    palette.windowText: ink
    palette.base: panel
    palette.text: ink
    palette.button: inner
    palette.buttonText: ink
    palette.highlight: blue
    palette.highlightedText: "#ffffff"

    function applyFilters() {
        const sorts = ["new","country","denomination","year","condition","value"]
        backend.filter(search.text,kind,sortBox.currentIndex < 0 ? "new" : sorts[sortBox.currentIndex])
    }
    function navigate(page) {
        const nextIsCollection = ["Genel Bakış","Tüm Koleksiyon","Banknotlar","Madeni Paralar"].indexOf(page)>=0
        const nextKind = page==="Banknotlar"?"banknote":page==="Madeni Paralar"?"coin":"all"
        const hadSearch = search.text.length > 0
        const hadKindChange = kind !== nextKind
        if (root.isCollection && !nextIsCollection && advanced.hasFilters) advanced.clearFilters()
        currentPage = page
        kind = nextKind
        if (hadSearch) {
            search.text = ""
        }
        debounce.stop()
        detailTabs.currentIndex = 0
        if (hadSearch || hadKindChange) {
            applyFilters()
        }
    }
    function targetText(s) {
        return s.goals ? s.completed+"/"+s.goals+" kupür · %"+s.percent+" · "+s.missing+" eksik" : "Takipte kupür yok"
    }
    function displayValue() {
        if (backend.stats.value === null || backend.stats.value === undefined) return "—"
        return Number(backend.stats.value).toLocaleString(Qt.locale("tr_TR"),"f",2)+" "+backend.stats.base
    }
    function openEditor(record) {
        editor.record=record || ({})
        countryField.text=record.country || ""
        currencyField.text=record.currency || ""
        denominationField.text=record.denomination || ""
        typeField.currentIndex=record.kind==="coin"?1:0
        yearField.text=record.year ? String(record.year) : ""
        quantityField.value=record.quantity || 1
        conditionField.currentIndex=Math.max(0,conditionField.model.indexOf(record.condition || "Belirtilmedi"))
        notesField.text=record.notes || ""
        serial.text=record.serial||""
        mint.text=record.mint||""
        method.text=record.method||""
        acquired.text=record.acquired||""
        editor.more=[];editor.removed=[]
        editor.front=""
        editor.back=""
        editor.open()
    }
    Connections {
        target: backend
        function onSaved(){editor.close();advanced.reset();root.navigate("Tüm Koleksiyon")}
        function onMessage(text) { root.notice=text; noticeTimer.restart() }
    }
    Timer { id: noticeTimer; interval: 8000; onTriggered: root.notice="" }

    component BodyText: Label { textFormat:Text.PlainText; color: root.ink; font.pixelSize: 14; elide: Text.ElideRight }
    component MutedText: Label { textFormat:Text.PlainText; color: root.muted; font.pixelSize: 12; wrapMode: Text.WordWrap }
    component Heading: Label { textFormat:Text.PlainText; color: root.ink; font.pixelSize: 18; font.bold: true; elide: Text.ElideRight }
    component Card: Rectangle { color: root.panel; radius: 13; border.color: root.stroke; border.width: 1 }
    component Action: Button {
        id: action
        property bool primary: false
        font.pixelSize: 13
        padding: 11
        contentItem: Label {
            text: action.text; color: action.primary?"#ffffff":root.ink
            horizontalAlignment: Text.AlignHCenter; verticalAlignment: Text.AlignVCenter
            font: action.font; elide: Text.ElideRight
        }
        background: Rectangle {
            radius: 8
            color: action.primary ? (action.down?"#194aab":root.blue) : (action.down?root.stroke:root.inner)
            border.color: action.hovered ? root.blue : "transparent"
            opacity: action.enabled?1:0.45
        }
    }
    component Stat: Card {
        property string symbol
        property string value
        property string caption
        property color accent: root.blue
        Layout.fillWidth: true
        Layout.preferredHeight: 86
        RowLayout {
            anchors.fill: parent; anchors.margins: 14; spacing: 12
            Rectangle {
                Layout.preferredWidth: 48; Layout.preferredHeight: 48; radius: 12
                color: Qt.rgba(accent.r,accent.g,accent.b,0.15)
                Label { anchors.centerIn: parent; text: symbol; font.pixelSize: 25; color: accent }
            }
            ColumnLayout {
                Layout.fillWidth: true; spacing: 4
                Label { text: value; color: root.ink; font.pixelSize: 21; font.bold: true; Layout.fillWidth: true; elide: Text.ElideRight }
                MutedText { text: caption; Layout.fillWidth: true }
            }
        }
    }
    component PhotoPanel: Rectangle {
        id: face
        property string caption
        property string imageUrl
        property string originalUrl
        property string faceKey: ""
        color: root.inner; radius: 8
        border.color: root.stroke
        Layout.fillWidth: true; Layout.fillHeight: true
        Image {
            anchors.fill: parent; anchors.margins: 8
            source: face.imageUrl
            fillMode: Image.PreserveAspectFit; asynchronous: true
            visible: source.toString().length>0
        }
        Column {
            anchors.centerIn: parent
            visible: face.imageUrl.length===0
            spacing: 6
            Label { anchors.horizontalCenter: parent.horizontalCenter; text: "▧"; color: root.muted; font.pixelSize: 34 }
            MutedText { text: face.caption+" yüklenmedi" }
        }
        Rectangle {
            anchors.left: parent.left; anchors.bottom: parent.bottom; anchors.margins: 8
            radius: 5; color: root.panel; width: faceLabel.implicitWidth+16; height: 24
            MutedText { id: faceLabel; anchors.centerIn: parent; text: face.caption }
        }
        Row {
            visible: !!face.faceKey && face.imageUrl.length>0 && !!root.item.id
            anchors.right: parent.right; anchors.bottom: parent.bottom; anchors.margins: 8
            spacing: 6
            Action {
                text: "Kırp"; font.pixelSize: 11; padding: 5
                onClicked: { cropDialog.faceKey = face.faceKey; cropDialog.previewUrl = face.imageUrl; cropDialog.open() }
            }
            Action {
                text: "↻ 90°"; font.pixelSize: 11; padding: 5
                onClicked: backend.rotatePhoto(root.item.id, face.faceKey, 90)
            }
        }
        TapHandler { enabled: face.imageUrl.length>0; onTapped: { enlarged.source=face.originalUrl || face.imageUrl; zoom.open() } }
    }

    RowLayout {
        enabled: !backend.extra.busy; anchors.fill: parent; spacing: 0
        Rectangle {
            Layout.preferredWidth: 256; Layout.fillHeight: true; color: root.sidebar
            ColumnLayout {
                anchors.fill: parent; anchors.margins: 14; spacing: 9
                RowLayout {
                    Layout.fillWidth: true; Layout.preferredHeight: 70; spacing: 10
                    Image {
                        Layout.preferredWidth: 60; Layout.preferredHeight: 60
                        source: "../assets/monetra-192.png"; mipmap: true; fillMode: Image.PreserveAspectFit
                    }
                    ColumnLayout {
                        Layout.fillWidth: true; spacing: 4
                        Heading { text: "Monetra"; font.pixelSize: 23 }
                        MutedText { text: "Dünya Paraları Atlası"; Layout.fillWidth: true }
                    }
                }
                Rectangle { Layout.fillWidth: true; height: 1; color: root.stroke }
                Repeater {
                    model: [
                        ["home","Genel Bakış"],["grid","Tüm Koleksiyon"],["banknote","Banknotlar"],["coins","Madeni Paralar"],
                        ["flag","Ülkeler"],["globe","Dünya Paraları Atlası"],["scan","Akıllı Tanıma"],
                        ["star","İstek Listesi"],["trend","Değer Analizi"],["bars","İstatistikler"],["settings","Yedekleme ve Ayarlar"]
                    ]
                    delegate: Button {
                        id: nav
                        required property var modelData
                        Layout.fillWidth: true; Layout.preferredHeight: Math.min(48,(root.height-305)/11)
                        onClicked: root.navigate(modelData[1])
                        background: Rectangle {
                            radius: 10
                            color: root.currentPage===nav.modelData[1]?root.blue:nav.hovered?root.inner:"transparent"
                        }
                        contentItem: RowLayout {
                            spacing: 12
                            Item {
                                Layout.preferredWidth: 28; Layout.preferredHeight: 24
                                NavIcon {
                                    anchors.centerIn: parent
                                    name: nav.modelData[0]
                                    width: 20; height: 20
                                    strokeColor: root.currentPage===nav.modelData[1]?"#ffffff":root.muted
                                }
                            }
                            Label { color: root.currentPage===nav.modelData[1]?"#ffffff":root.ink; text: nav.modelData[1]; font.pixelSize: 14; Layout.fillWidth: true; elide: Text.ElideRight }
                        }
                    }
                }
                Item { Layout.fillHeight: true }
                Rectangle { Layout.fillWidth: true; height: 1; color: root.stroke }
                RowLayout {
                    Layout.fillWidth: true
                    BodyText { text: backend.dark?"Koyu tema":"Açık tema"; Layout.fillWidth: true }
                    Switch { checked: backend.dark; onToggled: backend.setDark(checked) }
                }
                MutedText { text: "v0.16.0 · Geliştirme sürümü"; Layout.fillWidth: true }
            }
        }

        ColumnLayout {
            Layout.fillWidth: true; Layout.fillHeight: true; Layout.margins: 17; spacing: 13
            RowLayout {
                Layout.fillWidth: true; spacing: 11
                TextField {
                    id: search; visible:root.isCollection||root.isAtlas||root.currentPage==="Değer Analizi"
                    Layout.fillWidth: true; Layout.preferredHeight: 45
                    placeholderText: root.isAtlas?"Atlas içinde ülke, birim veya seri ara...":"Para ara (ülke, birim, değer, yıl...)"
                    color: root.ink; placeholderTextColor: root.muted; selectByMouse: true
                    onTextChanged: debounce.restart()
                    background: Rectangle { radius: 12; color: root.panel; border.color: search.activeFocus?root.blue:root.stroke }
                }
                Timer { id: debounce; interval: 180; onTriggered: root.applyFilters() }
                ModernCombo {
                    id: sortBox
                    Layout.preferredWidth: 158; model: ["Son eklenen","Ülke","Nominal değer","Basım yılı","Kondisyon","Piyasa değeri"]
                    onActivated: root.applyFilters()
                    visible: root.isListPage
                }
                Action { text:advanced.hasFilters?"Filtreler •":"Filtreler";visible:root.isListPage;onClicked:advanced.open() }
                Action { text:"Rapor"; visible:root.isListPage; onClicked:exportFile.open() }
                Action { text: "＋ Para ekle"; primary: true; onClicked: root.openEditor({}) }
            }
            RowLayout {
                Layout.fillWidth: true; spacing: 10
                Stat { symbol: "◎"; value: String(backend.stats.countries || 0); caption: "Ülke"; accent: "#6aa5ff" }
                Stat { symbol: "▱"; value: String(backend.stats.banknotes || 0); caption: "Banknot"; accent: root.green }
                Stat { symbol: "◉"; value: String(backend.stats.coins || 0); caption: "Madeni para"; accent: root.gold }
                Stat { symbol: "★"; value: String(backend.stats.total || 0); caption: "Toplam parça"; accent: root.gold }
                Stat { symbol: "◇"; value: root.displayValue(); caption: !backend.stats.total ? "Tahmini değer" : (backend.stats.valued===backend.stats.total ? "Tahmini değer" : "Tahmini değer · "+(backend.stats.valued||0)+"/"+backend.stats.total+" parça"); accent: root.green }
            }
            StackLayout {
                Layout.fillWidth: true; Layout.fillHeight: true
                currentIndex: root.currentPage==="Genel Bakış"?5:root.isCollection?0:root.isAtlas?1:root.currentPage==="Değer Analizi"?2:root.currentPage==="İstatistikler"?3:4

                // Collection and dashboard share the same approved layout.
                ColumnLayout {
                    spacing: 12
                    RowLayout {
                        Layout.fillWidth: true; Layout.fillHeight: true; spacing: 11
                        Card {
                            Layout.preferredWidth: Math.max(275,(root.width-256)*0.25); Layout.fillHeight: true
                            ColumnLayout {
                                anchors.fill: parent; anchors.margins: 12; spacing: 10
                                Heading { text: "Koleksiyonunuz"; Layout.fillWidth: true }
                                RowLayout {
                                    Layout.fillWidth: true; spacing: 3
                                    Action { text: "Tümü"; Layout.fillWidth: true; primary: root.kind==="all"; onClicked: {root.kind="all";root.applyFilters()} }
                                    Action { text: "Banknot"; Layout.fillWidth: true; primary: root.kind==="banknote"; onClicked: {root.kind="banknote";root.applyFilters()} }
                                    Action { text: "Madeni"; Layout.fillWidth: true; primary: root.kind==="coin"; onClicked: {root.kind="coin";root.applyFilters()} }
                                }
                                GridView {
                                    id: grid
                                    Layout.fillWidth: true; Layout.fillHeight: true; clip: true
                                    model: backend.items
                                    cellWidth: width/2; cellHeight: 145
                                    ScrollBar.vertical: ScrollBar { policy: ScrollBar.AsNeeded }
                                    delegate: Item {
                                        id: tile
                                        required property var modelData
                                        width: grid.cellWidth; height: grid.cellHeight
                                        Rectangle {
                                            anchors.fill: parent; anchors.margins: 4; radius: 9
                                            color: root.inner; border.width: root.item.id===tile.modelData.id?2:1
                                            border.color: root.item.id===tile.modelData.id?root.blue:root.stroke
                                            ColumnLayout {
                                                anchors.fill: parent; anchors.margins: 8; spacing: 4
                                                Image { Layout.fillWidth: true; Layout.fillHeight: true; source: tile.modelData.front_url; fillMode: Image.PreserveAspectFit; asynchronous: true; visible: tile.modelData.front_url!=="" }
                                                Label { visible: tile.modelData.front_url===""; text: tile.modelData.kind==="coin"?"◉":"▱"; font.pixelSize: 40; color: root.muted; Layout.alignment: Qt.AlignHCenter; Layout.fillHeight: true; verticalAlignment: Text.AlignVCenter }
                                                BodyText { text: tile.modelData.country; Layout.fillWidth: true; horizontalAlignment: Text.AlignHCenter }
                                                MutedText { text: tile.modelData.denomination+" "+tile.modelData.currency+" · "+tile.modelData.quantity+" adet"; Layout.fillWidth: true; horizontalAlignment: Text.AlignHCenter }
                                            }
                                            TapHandler { onTapped: { backend.select(tile.modelData.id); detailTabs.currentIndex=0 } }
                                        }
                                    }
                                    Label { anchors.centerIn: parent; visible: grid.count===0; text: search.text?"Eşleşen kayıt yok.":"Henüz para eklenmedi."; color: root.muted; font.pixelSize: 14 }
                                }
                                Action { text: "＋ Fotoğraf / para ekle"; Layout.fillWidth: true; primary: true; onClicked: root.openEditor({}) }
                            }
                        }
                        Card {
                            Layout.fillWidth: true; Layout.fillHeight: true
                            ColumnLayout {
                                anchors.fill: parent; anchors.margins: 15; spacing: 12
                                RowLayout {
                                    Layout.fillWidth: true
                                    Flag { code:root.linked.iso2 || (root.linked.country==="Euro Bölgesi"?"EU":"");visible:!!code }
                                    Heading { text: root.item.id ? root.item.country+" – "+root.item.currency : "Koleksiyon detayları"; Layout.fillWidth: true; font.pixelSize: 24 }
                                    Rectangle {
                                        property string status:root.linked.selected_variant?.status||""
                                        visible:!!status && root.width>1280
                                        Layout.preferredWidth:badge.implicitWidth+20;Layout.preferredHeight:30;radius:15
                                        color:status.startsWith("Tedavülde (")||status==="Tedavülde"?"#18543e":"#604622"
                                        Label {id:badge;anchors.centerIn:parent;color:"white";text:parent.status;font.pixelSize:12}
                                    }
                                    Action { text: "Düzenle"; visible: !!root.item.id; onClicked: root.openEditor(root.item) }
                                    Action { text: "Sil"; visible: !!root.item.id; onClicked: deleteDialog.open() }
                                }
                                RowLayout {
                                    Layout.fillWidth: true; Layout.fillHeight: true; Layout.minimumHeight: 155; spacing: 12
                                    PhotoPanel { caption: "Ön yüz"; faceKey: "front"; imageUrl: root.item.front_url || ""; originalUrl: root.item.front_original || "" }
                                    PhotoPanel { caption: "Arka yüz"; faceKey: "back"; imageUrl: root.item.back_url || ""; originalUrl: root.item.back_original || "" }
                                }
                                TabBar {
                                    id: detailTabs
                                    Layout.fillWidth: true
                                    spacing: 4
                                    padding: 4
                                    background: Rectangle {
                                        radius: 10
                                        color: root.inner
                                        border.width: 1
                                        border.color: root.stroke
                                    }
                                    Repeater {
                                        model: ["Genel Bilgiler", "Seri Bilgileri", "Koleksiyon Durumu", "Notlar"]
                                        delegate: TabButton {
                                            id: segTab
                                            required property string modelData
                                            required property int index
                                            text: modelData
                                            height: 32
                                            font.pixelSize: 13
                                            font.weight: segTab.checked ? Font.DemiBold : Font.Normal
                                            contentItem: Label {
                                                text: segTab.text
                                                font: segTab.font
                                                color: segTab.checked ? "#ffffff" : (segTab.hovered ? root.ink : root.muted)
                                                horizontalAlignment: Text.AlignHCenter
                                                verticalAlignment: Text.AlignVCenter
                                                elide: Text.ElideRight
                                            }
                                            background: Rectangle {
                                                radius: 7
                                                color: segTab.checked ? root.blue : (segTab.hovered ? Qt.rgba(root.blue.r, root.blue.g, root.blue.b, 0.10) : "transparent")
                                            }
                                        }
                                    }
                                }
                                Rectangle {
                                    color: root.inner; radius: 9; Layout.fillWidth: true; Layout.preferredHeight: 148
                                    StackLayout {
                                        anchors.fill: parent; anchors.margins: 12; currentIndex: detailTabs.currentIndex
                                        RowLayout {
                                            ColumnLayout {
                                                Layout.fillWidth: true
                                                BodyText { text: "Para birimi: "+(root.item.currency || "—")+" "+(root.linked.code||"")+" "+(root.linked.symbol||"") }
                                                BodyText { text: "Nominal değer: "+(root.item.denomination || "—") }
                                                BodyText { text: "Tür: "+(root.item.kind_label || "—") }
                                                BodyText { text: "Basım yılı: "+(root.item.year || "—") }
                                            }
                                            ColumnLayout {
                                                Layout.fillWidth: true
                                                BodyText { text: "Emisyon: "+(root.linked.title || "Katalog eşleşmesi yok"); Layout.fillWidth: true }
                                                BodyText { text: "Tedavül: "+(root.linked.selected_variant ? root.linked.selected_variant.status : "Doğrulanmadı"); Layout.fillWidth: true }
                                                BodyText { text: "Kondisyon: "+(root.item.condition || "—") }
                                                BodyText {text:root.linked.selected_variant?.title||"";Layout.fillWidth:true;visible:!!root.linked.id}
                                            }
                                        }
                                        ColumnLayout {
                                            Heading { text: root.linked.title ? root.linked.title+" · "+root.linked.selected_variant.title:"Katalog serisi bağlanmadı";Layout.fillWidth:true }
                                            Action {visible:!!root.item.id;text:"Seri bağlantısını düzenle";onClicked:linkDialog.open()}
                                            MutedText { text: root.linked.id ? root.linked.line+" · "+root.linked.position+". kupür · "+root.linked.issuer+" · "+root.linked.variants.filter(v=>v.owned>0).length+"/"+root.linked.variants.length+" varyant" : "Atlas içindeki uygun katalog varyantından koleksiyon kaydı oluşturabilirsiniz."; Layout.fillWidth: true }
                                        }
                                        ColumnLayout {
                                            ListView {
                                                Layout.fillWidth:true;Layout.preferredHeight:54;visible:count>0
                                                model:backend.gallery;orientation:ListView.Horizontal;clip:true;spacing:8
                                                delegate:Image {required property var modelData;source:modelData.thumb;width:80;height:52;fillMode:Image.PreserveAspectFit;asynchronous:true
                                                    TapHandler {onTapped:{enlarged.source=modelData.url;zoom.open()}}}
                                            }
                                            BodyText { text: "Sahip olunan adet: "+(root.item.quantity || 0) }
                                            MutedText { text: "Katalog eşleşmesi, aynı kupürün farklı tasarımlarını ayırt eder."; Layout.fillWidth: true }
                                        }
                                        ScrollView {
                                            Layout.fillWidth: true; Layout.fillHeight: true
                                            TextArea { readOnly: true; text: root.item.notes || "Not eklenmedi."; color: root.ink; wrapMode: TextEdit.Wrap }
                                        }
                                    }
                                }
                            }
                        }
                    }
                    RowLayout {
                        Layout.fillWidth: true; spacing: 10
                        Card {
                            Layout.fillWidth: true; Layout.preferredHeight: 150
                            ColumnLayout {
                                anchors.fill: parent; anchors.margins: 12
                                Heading { text: "Seri Tamamlama Durumu"; Layout.fillWidth: true }
                                ListView {
                                    Layout.fillWidth:true; Layout.preferredHeight:46; clip:true
                                    orientation:ListView.Horizontal; spacing:4
                                    model:root.linked.variants||[]
                                    delegate: Rectangle {
                                        required property var modelData
                                        width:53;height:44;radius:5;color:root.inner
                                        border.color:modelData.id===root.item.variant_id?root.blue:(modelData.owned?root.green:root.stroke)
                                        border.width:modelData.id===root.item.variant_id?2:1
                                        opacity:modelData.excluded?0.48:1
                                        Image {anchors.fill:parent;anchors.margins:4;source:modelData.thumb||"";fillMode:Image.PreserveAspectFit;asynchronous:true}
                                        BodyText {anchors.centerIn:parent;visible:!modelData.thumb;text:modelData.denomination;color:modelData.owned?root.green:root.muted;font.pixelSize:12}
                                        TapHandler {enabled:!!modelData.thumb;onTapped:{enlarged.source=modelData.thumb;zoom.open()}}
                                    }
                                }
                                ProgressBar {
                                    Layout.fillWidth: true
                                    value: root.linked.goals ? root.linked.completed/root.linked.goals:0
                                }
                                MutedText { text: root.linked.variants ? root.linked.position+". sırada · "+targetText(root.linked):"Atlas eşleşmesi bekleniyor."; Layout.fillWidth: true }
                            }
                        }
                        Card {
                            Layout.fillWidth: true; Layout.preferredHeight: 150
                            ColumnLayout {
                                anchors.fill: parent; anchors.margins: 12
                                Heading { text: "Koleksiyon Değerleri"; Layout.fillWidth: true }
                                MutedText { text: "Tahmini piyasa değeri ("+backend.stats.base+")" }
                                Label { text: root.displayValue(); color: root.ink; font.pixelSize: 25; font.bold: true }
                                MutedText { text: (backend.stats.valued || 0)+" / "+(backend.stats.total || 0)+" parça değerli"; Layout.fillWidth: true }
                            }
                        }
                        Card {
                            Layout.fillWidth: true; Layout.preferredHeight: 150
                            ColumnLayout {
                                anchors.fill: parent; anchors.margins: 12
                                Heading { text: "İstatistikler"; Layout.fillWidth: true }
                                RowLayout {
                                    Layout.fillWidth:true;spacing:14
                                    Canvas {
                                        id:distribution
                                        Layout.preferredWidth:80; Layout.preferredHeight:80
                                        property real fraction:backend.stats.total?backend.stats.banknotes/backend.stats.total:0
                                        property int total:backend.stats.total
                                        property color emptyColor:root.stroke
                                        onFractionChanged:requestPaint()
                                        onTotalChanged:requestPaint()
                                        onEmptyColorChanged:requestPaint()
                                        onPaint:{
                                            const ctx=getContext("2d")
                                            ctx.clearRect(0,0,width,height)
                                            ctx.lineWidth=12
                                            ctx.beginPath();ctx.arc(40,40,33,0,2*Math.PI)
                                            ctx.strokeStyle=total?root.gold:emptyColor;ctx.stroke()
                                            if(fraction>0){
                                                ctx.beginPath();ctx.arc(40,40,33,-Math.PI/2,2*Math.PI*fraction-Math.PI/2)
                                                ctx.strokeStyle=root.blue;ctx.stroke()
                                            }
                                        }
                                        BodyText {anchors.centerIn:parent;text:distribution.total}
                                    }
                                    ColumnLayout {
                                        BodyText {text:"Banknot  "+backend.stats.banknotes}
                                        BodyText {text:"Madeni  "+backend.stats.coins;color:root.gold}
                                    }
                                }
                            }
                        }
                    }
                }

                // Independent catalog; user inventory is never the denominator.
                RowLayout {
                    spacing: 12
                    Card {
                        Layout.preferredWidth: 340; Layout.fillHeight: true
                        property string atlasRegion: ""
                        property string atlasCountry: ""
                        property var expandedCountries: ({})
                        property var regionMap: ({
                            "Türkiye": "Türkiye & Kafkasya",
                            "Azerbaycan": "Türkiye & Kafkasya",
                            "Gürcistan": "Türkiye & Kafkasya",
                            "Ermenistan": "Türkiye & Kafkasya",
                            "Euro Bölgesi": "Avrupa",
                            "Birleşik Krallık": "Avrupa",
                            "Arnavutluk": "Avrupa",
                            "Bosna-Hersek": "Avrupa",
                            "Bulgaristan": "Avrupa",
                            "Hırvatistan": "Avrupa",
                            "Kuzey Makedonya": "Avrupa",
                            "Macaristan": "Avrupa",
                            "Moldova": "Avrupa",
                            "Romanya": "Avrupa",
                            "Slovenya": "Avrupa",
                            "Sırbistan": "Avrupa",
                            "Yunanistan": "Avrupa",
                            "Yugoslavya": "Avrupa",
                            "Kazakistan": "Orta Asya & Rusya",
                            "Kırgızistan": "Orta Asya & Rusya",
                            "Moğolistan": "Orta Asya & Rusya",
                            "Rusya": "Orta Asya & Rusya",
                            "Sovyetler Birliği": "Orta Asya & Rusya",
                            "Tacikistan": "Orta Asya & Rusya",
                            "Türkmenistan": "Orta Asya & Rusya",
                            "Özbekistan": "Orta Asya & Rusya",
                            "Irak": "Orta Doğu & Afrika",
                            "İran": "Orta Doğu & Afrika",
                            "Suriye": "Orta Doğu & Afrika",
                            "Mısır": "Orta Doğu & Afrika",
                            "Suudi Arabistan": "Orta Doğu & Afrika",
                            "Güney Afrika": "Orta Doğu & Afrika",
                            "Fas": "Orta Doğu & Afrika",
                            "Nijerya": "Orta Doğu & Afrika",
                            "Birleşik Arap Emirlikleri": "Orta Doğu & Afrika",
                            "Katar": "Orta Doğu & Afrika",
                            "Ürdün": "Orta Doğu & Afrika",
                            "İsviçre": "Avrupa",
                            "Norveç": "Avrupa",
                            "İsveç": "Avrupa",
                            "Danimarka": "Avrupa",
                            "Polonya": "Avrupa",
                            "Çekya": "Avrupa",
                            "Ukrayna": "Avrupa",
                            "Amerika Birleşik Devletleri": "Amerika & Asya-Pasifik",
                            "Kanada": "Amerika & Asya-Pasifik",
                            "Avustralya": "Amerika & Asya-Pasifik",
                            "Japonya": "Amerika & Asya-Pasifik",
                            "Çin": "Amerika & Asya-Pasifik",
                            "Güney Kore": "Amerika & Asya-Pasifik",
                            "Hindistan": "Amerika & Asya-Pasifik",
                            "Brezilya": "Amerika & Asya-Pasifik",
                            "Meksika": "Amerika & Asya-Pasifik",
                            "Arjantin": "Amerika & Asya-Pasifik",
                            "Tayland": "Amerika & Asya-Pasifik",
                            "Endonezya": "Amerika & Asya-Pasifik",
                            "Malezya": "Amerika & Asya-Pasifik",
                            "Singapur": "Amerika & Asya-Pasifik",
                            "Yeni Zelanda": "Amerika & Asya-Pasifik",
                            "Pakistan": "Amerika & Asya-Pasifik"
                        })
                        property var regionNames: ["Tüm bölgeler", "Türkiye & Kafkasya", "Avrupa", "Orta Asya & Rusya", "Orta Doğu & Afrika", "Amerika & Asya-Pasifik"]
                        property var groups: groupedSeries()
                        property var countries: countryList()
                        property int visibleSeriesCount: groups.reduce((acc, g) => acc + g.items.length, 0)
                        function regionOf(country) {
                            return regionMap[country] || "Diğer"
                        }
                        function groupedSeries() {
                            const map = {}
                            const order = []
                            const rows = backend.series || []
                            for (let i = 0; i < rows.length; i++) {
                                const s = rows[i]
                                if (atlasRegion && regionOf(s.country) !== atlasRegion) continue
                                if (atlasCountry && s.country !== atlasCountry) continue
                                if (!map[s.country]) {
                                    map[s.country] = { country: s.country, iso2: s.iso2 || "", items: [] }
                                    order.push(s.country)
                                }
                                map[s.country].items.push(s)
                            }
                            return order.map(k => map[k])
                        }
                        function countryList() {
                            const seen = {}
                            const names = []
                            const rows = backend.series || []
                            for (let i = 0; i < rows.length; i++) {
                                const name = rows[i].country
                                if (atlasRegion && regionOf(name) !== atlasRegion) continue
                                if (!seen[name]) { seen[name] = true; names.push(name) }
                            }
                            return ["Tüm ülkeler (" + names.length + ")"].concat(names)
                        }
                        function isCountryOpen(name) {
                            if (atlasCountry || search.text.trim().length > 0) return true
                            if (expandedCountries[name] !== undefined) return !!expandedCountries[name]
                            return root.series && root.series.country === name
                        }
                        function toggleCountry(name) {
                            const next = Object.assign({}, expandedCountries)
                            next[name] = !isCountryOpen(name)
                            expandedCountries = next
                        }
                        id: atlasSidebar
                        ColumnLayout {
                            anchors.fill: parent; anchors.margins: 14; spacing: 9
                            Heading { text: "Dünya Paraları Atlası"; Layout.fillWidth: true }
                            MutedText { text: atlasSidebar.groups.length+" ülke · "+atlasSidebar.visibleSeriesCount+" seri"; Layout.fillWidth: true }
                            RowLayout {
                                Action { text: "Tümü"; primary: root.kind==="all"; onClicked: {root.kind="all";root.applyFilters()} }
                                Action { text: "Banknot"; primary: root.kind==="banknote"; onClicked: {root.kind="banknote";root.applyFilters()} }
                                Action { text: "Madeni"; primary: root.kind==="coin"; onClicked: {root.kind="coin";root.applyFilters()} }
                            }
                            ModernCombo {
                                id: atlasRegionBox
                                Layout.fillWidth: true
                                model: atlasSidebar.regionNames
                                currentIndex: atlasSidebar.atlasRegion ? Math.max(0, model.indexOf(atlasSidebar.atlasRegion)) : 0
                                onActivated: function(idx) {
                                    atlasSidebar.atlasRegion = idx === 0 ? "" : String(model[idx])
                                    atlasSidebar.atlasCountry = ""
                                    const groups = atlasSidebar.groups
                                    if (groups.length && groups[0].items.length) {
                                        if (!root.series || atlasSidebar.regionOf(root.series.country) !== atlasSidebar.atlasRegion && atlasSidebar.atlasRegion !== "") {
                                            backend.selectSeries(groups[0].items[0].id)
                                        }
                                    }
                                }
                            }
                            ModernCombo {
                                id: atlasCountryBox
                                Layout.fillWidth: true
                                model: atlasSidebar.countries
                                currentIndex: atlasSidebar.atlasCountry ? Math.max(0, model.indexOf(atlasSidebar.atlasCountry)) : 0
                                onActivated: function(idx) {
                                    atlasSidebar.atlasCountry = idx === 0 ? "" : String(model[idx])
                                    const groups = atlasSidebar.groups
                                    if (groups.length && groups[0].items.length) {
                                        if (!root.series || root.series.country !== groups[0].country) {
                                            backend.selectSeries(groups[0].items[0].id)
                                        }
                                    }
                                }
                            }
                            ListView {
                                id: seriesList
                                Layout.fillWidth: true; Layout.fillHeight: true; clip: true; spacing: 6
                                model: atlasSidebar.groups
                                delegate: Column {
                                    id: countryGroup
                                    required property var modelData
                                    width: seriesList.width
                                    spacing: 4
                                    property bool open: atlasSidebar.isCountryOpen(modelData.country)
                                    Rectangle {
                                        width: countryGroup.width; height: 42; radius: 9
                                        color: countryGroup.open ? Qt.rgba(root.blue.r, root.blue.g, root.blue.b, backend.dark ? 0.22 : 0.12) : root.inner
                                        border.color: countryGroup.open ? root.blue : root.stroke
                                        border.width: 1
                                        RowLayout {
                                            anchors.fill: parent; anchors.leftMargin: 10; anchors.rightMargin: 10; spacing: 8
                                            Flag { code: countryGroup.modelData.iso2 || (countryGroup.modelData.country==="Euro Bölgesi"?"EU":"") }
                                            BodyText {
                                                text: countryGroup.modelData.country
                                                font.bold: true
                                                Layout.fillWidth: true
                                            }
                                            Rectangle {
                                                radius: 6; color: root.panel; height: 20; width: countLbl.implicitWidth + 12
                                                MutedText { id: countLbl; anchors.centerIn: parent; text: countryGroup.modelData.items.length+" seri"; font.pixelSize: 11 }
                                            }
                                            Label { text: countryGroup.open ? "▾" : "▸"; color: root.muted; font.pixelSize: 14 }
                                        }
                                        TapHandler { onTapped: atlasSidebar.toggleCountry(countryGroup.modelData.country) }
                                    }
                                    Column {
                                        visible: countryGroup.open
                                        width: countryGroup.width
                                        leftPadding: 14
                                        spacing: 4
                                        Repeater {
                                            model: countryGroup.modelData.items
                                            delegate: Rectangle {
                                                id: seriesTile
                                                required property var modelData
                                                width: countryGroup.width - 14; height: 50; radius: 8
                                                property bool selected: root.series.id === modelData.id
                                                color: selected ? root.blue : root.inner
                                                RowLayout {
                                                    anchors.fill: parent; anchors.leftMargin: 9; anchors.rightMargin: 9; spacing: 7
                                                    Label {
                                                        text: seriesTile.modelData.kind === "coin" ? "◉" : "▱"
                                                        color: seriesTile.selected ? "#e7edff" : (seriesTile.modelData.kind === "coin" ? root.gold : root.green)
                                                        font.pixelSize: 14
                                                    }
                                                    ColumnLayout {
                                                        Layout.fillWidth: true; spacing: 1
                                                        BodyText {
                                                            text: seriesTile.modelData.title
                                                            font.pixelSize: 12
                                                            color: seriesTile.selected ? "white" : root.ink
                                                            Layout.fillWidth: true
                                                        }
                                                        MutedText {
                                                            text: seriesTile.modelData.currency + " · " + (seriesTile.modelData.start_year || "Yıl bilinmiyor")
                                                            font.pixelSize: 11
                                                            color: seriesTile.selected ? "#e7edff" : root.muted
                                                            Layout.fillWidth: true
                                                        }
                                                    }
                                                }
                                                TapHandler { onTapped: backend.selectSeries(seriesTile.modelData.id) }
                                            }
                                        }
                                    }
                                }
                                Label { anchors.centerIn: parent; visible: seriesList.count===0; text: "Katalog kaydı bulunmuyor."; color: root.muted }
                            }
                            Action {text:"Numista’da ara"; Layout.fillWidth:true;onClicked:{remoteQuery.text=search.text;remote.open()}}
                            Action { text: "Katalog JSON içe aktar"; primary: true; Layout.fillWidth: true; onClicked: catalogDialog.open() }
                        }
                    }
                    Card {
                        Layout.fillWidth: true; Layout.fillHeight: true
                        ColumnLayout {
                            anchors.fill: parent; anchors.margins: 16; spacing: 10
                            Heading { text: root.series.id ? root.series.country+" — "+root.series.title:"Emisyon serileri"; font.pixelSize: 24; Layout.fillWidth: true }
                            MutedText { text: root.series.id ? (root.series.description || "")+"\n"+(root.series.start_year || "?")+" – "+(root.series.end_year || "?")+" · "+(root.series.coverage==="complete"?"Tam katalog beyanı":"Kısmi katalog") : "Atlas verisi kişisel koleksiyondan bağımsızdır. Eşleşen seri bulunamadı. Aramayı veya filtreleri değiştirin."; Layout.fillWidth: true }
                            MutedText { text: root.series.source_url ? "Kaynak beyanı: "+root.series.source_url+" · "+root.series.checked_on : ""; Layout.fillWidth: true; visible: !!root.series.id }
                            BodyText {text:targetText(backend.extra.summary)+" · "+backend.extra.summary.variants_owned+"/"+backend.extra.summary.targets+" varyant"; Layout.fillWidth:true}
                            RowLayout {
                                ModernField {id:asOf;placeholderText:"YYYY-AA-GG";Layout.preferredWidth:132;maximumLength:10;onAccepted:backend.atlasDate(text)}
                                Action {text:"Tarihe bak";onClicked:backend.atlasDate(asOf.text)}
                                Action {text:"Bugün";onClicked:{asOf.clear();backend.atlasDate("")}}
                                BodyText {text:backend.extra.atlas_day||"Bugün";color:root.gold}
                            }
                            RowLayout {
                                ModernCombo {id:ownership; model:["Tüm kupürler","Eksikler","Koleksiyonumda","İstisnalar"]}
                                ModernCombo {id:circulation;model:["Tüm dönemler","Tedavülde","Tedavülden kalkmış","Doğrulanmadı","Sadece koleksiyonluk","Henüz tedavülde değil","Durum yeniden doğrulanmalı"]}
                                Item { Layout.fillWidth: true }
                                Action {
                                    id: inlineRemoteToggle
                                    property bool active: false
                                    text: active ? "Çevrimiçi küçük resimler: Açık" : "Çevrimiçi küçük resimler"
                                    primary: active
                                    onClicked: active = !active
                                }
                            }
                            ListView {
                                id: variantList
                                Layout.fillWidth: true; Layout.fillHeight: true; clip: true; spacing: 9
                                model: backend.variants.filter(v=>(ownership.currentIndex===0 || (ownership.currentIndex===1 ? !v.owned && !v.excluded : ownership.currentIndex===2?v.owned>0:!!v.excluded)) && (circulation.currentIndex===0 || v.status.startsWith(circulation.currentText)))
                                delegate: Rectangle {
                                    id: variantTile
                                    required property var modelData
                                    property bool isCoin: modelData.kind === "coin"
                                    property string thumbUrl: modelData.front || (inlineRemoteToggle.active && modelData.previewable && modelData.external?.length ? modelData.external[0] : "")
                                    width: variantList.width; height: isCoin ? 96 : 106; radius: 9; color: root.inner
                                    RowLayout {
                                        anchors.fill: parent; anchors.margins: 12; spacing: 14
                                        Item {
                                            visible: root.width >= 1300
                                            Layout.preferredWidth: variantTile.isCoin ? 72 : 156
                                            Layout.preferredHeight: variantTile.isCoin ? 72 : 80
                                            Layout.alignment: Qt.AlignVCenter
                                            Rectangle {
                                                visible: !variantTile.thumbUrl || thumbImg.status !== Image.Ready
                                                anchors.fill: parent
                                                radius: variantTile.isCoin ? 36 : 8
                                                color: root.panel
                                                border.width: 1; border.color: root.stroke
                                                Label {
                                                    visible: !variantTile.thumbUrl || thumbImg.status === Image.Error
                                                    anchors.centerIn: parent; color: root.gold
                                                    text: variantTile.modelData.denomination
                                                    font.pixelSize: 22; font.bold: true
                                                }
                                            }
                                            Image {
                                                id: thumbImg
                                                anchors.centerIn: parent
                                                width: parent.width; height: parent.height
                                                source: variantTile.thumbUrl
                                                fillMode: Image.PreserveAspectFit; asynchronous: true
                                                smooth: true; mipmap: true
                                            }
                                        }
                                        ColumnLayout {
                                            Layout.fillWidth: true
                                            Heading { text: variantTile.modelData.title; Layout.fillWidth: true }
                                            BodyText { text: variantTile.modelData.status+" · "+(variantTile.modelData.issue_date || "İhraç tarihi bilinmiyor"); Layout.fillWidth: true }
                                            MutedText { text: (variantTile.modelData.owned>0?"Koleksiyonda "+variantTile.modelData.owned+" adet":"Koleksiyonda yok")+(variantTile.modelData.excluded?" · istisna":"")+(variantTile.modelData.front?" · iki yüz":variantTile.modelData.external?.length?" · dış kaynak":" · görsel eksik"); Layout.fillWidth: true }
                                        }
                                        Action {text:"Detay";onClicked:{variantInfo.entry=variantTile.modelData;variantInfo.open()}}
                                        Action {text:"İste";visible:!variantTile.modelData.owned;onClicked:{wish.entry=variantTile.modelData;wish.open()}}
                                        Action {
                                            text: root.width<1300?"Ekle":"Koleksiyona ekle"; primary: true
                                            onClicked: root.openEditor({variant_id:variantTile.modelData.id,country:variantTile.modelData.country,currency:variantTile.modelData.currency,denomination:variantTile.modelData.denomination,kind:variantTile.modelData.kind})
                                        }
                                    }
                                }
                            }
                        }
                    }
                }

                Card {
                    ColumnLayout {
                        anchors.fill: parent; anchors.margins: 20; spacing: 14
                        RowLayout {
                            Heading { text: "Değer Analizi"; font.pixelSize: 24; Layout.fillWidth: true }
                            Action { text: "ECB kurlarını güncelle"; onClicked: backend.run("fx", {}) }
                        }
                        MutedText { text: "Değerlemeler parça başına ve kaynak belirterek kaydedilir. En son girilen tarihli kurlar toplamda kullanılır. Kuru eksik olanlar dışarıda kalır."; Layout.fillWidth: true }
                        RowLayout {
                            Layout.fillWidth: true; spacing: 12
                            Rectangle {
                                Layout.fillWidth: true; Layout.preferredHeight: 72; radius: 10
                                color: root.inner; border.width: 1; border.color: root.stroke
                                ColumnLayout {
                                    anchors.fill: parent; anchors.margins: 12; spacing: 2
                                    MutedText { text: "Alış bedeli toplamı" }
                                    Heading { text: (backend.stats.purchase || "—") + " " + backend.stats.base; font.pixelSize: 20 }
                                }
                                MutedText { anchors.right: parent.right; anchors.bottom: parent.bottom; anchors.margins: 12; text: (backend.stats.purchase_count || 0) + " parça" }
                            }
                            Rectangle {
                                Layout.fillWidth: true; Layout.preferredHeight: 72; radius: 10
                                color: root.inner; border.width: 1; border.color: root.stroke
                                ColumnLayout {
                                    anchors.fill: parent; anchors.margins: 12; spacing: 2
                                    MutedText { text: "Tahmini toplam değer" }
                                    Heading { text: root.displayValue(); font.pixelSize: 20; color: root.green }
                                }
                                MutedText { anchors.right: parent.right; anchors.bottom: parent.bottom; anchors.margins: 12; text: (backend.stats.valued || 0) + " / " + (backend.stats.total || 0) + " parça" }
                            }
                        }
                        Rectangle {
                            Layout.fillWidth: true; implicitHeight: valForm.implicitHeight + 24; radius: 11
                            color: root.inner; border.width: 1; border.color: root.stroke
                            ColumnLayout {
                                id: valForm
                                anchors.fill: parent; anchors.margins: 12; spacing: 10
                                ModernCombo {
                                    id: estimateItem; Layout.fillWidth: true
                                    model: backend.items.length ? backend.items.map(i=>i.country+" · "+i.denomination+" "+i.currency+" · "+(i.serial||i.year||i.id.slice(0,6))) : ["Henüz koleksiyon kaydı yok"]
                                    enabled: backend.items.length > 0
                                }
                                RowLayout {
                                    Layout.fillWidth: true; spacing: 10
                                    ModernCombo { id: valType; Layout.preferredWidth: 210; model: ["Piyasa tahmini","Alış bedeli","1 birimin TL karşılığı"] }
                                    ModernField { id: estimateAmount; Layout.fillWidth: true; placeholderText: "Parça başına tutar" }
                                    ModernField { id: estimateCurrency; Layout.preferredWidth: 100; text: "TRY"; placeholderText: "Birim" }
                                    ModernField { id: valDate; Layout.preferredWidth: 132; text: backend.extra.today; placeholderText: "YYYY-AA-GG" }
                                }
                                RowLayout {
                                    Layout.fillWidth: true; spacing: 10
                                    ModernField { id: gradeNote; visible: valType.currentIndex !== 2; Layout.fillWidth: true; placeholderText: "Kondisyonun değere etkisi (isteğe bağlı)"; maximumLength: 500 }
                                    ModernField { id: estimateSource; Layout.fillWidth: true; placeholderText: "Kaynak veya kişisel tahmin açıklaması" }
                                    Action {
                                        text: "Kaydet"; primary: true
                                        Layout.preferredWidth: 110
                                        enabled: valType.currentIndex === 2 || estimateItem.currentIndex >= 0
                                        onClicked: backend.run(valType.currentIndex===2?"rate":"valuation",{id:valType.currentIndex===2?"":backend.items[estimateItem.currentIndex].id,kind:valType.currentIndex===1?"purchase":"estimate",date:valDate.text,amount:estimateAmount.text,code:estimateCurrency.text,source:estimateSource.text,grade_note:gradeNote.text})
                                    }
                                }
                            }
                        }
                        ListView {
                            id: trend; Layout.fillWidth: true; Layout.preferredHeight: 105; orientation: ListView.Horizontal; spacing: 10; clip: true
                            property string selectedId: backend.items[estimateItem.currentIndex]?.id || ""
                            model: backend.extra.history.filter(x=>x.item_id===selectedId && x.kind==="estimate" && x.currency===estimateCurrency.text.toUpperCase()).reverse()
                            property real peak: model.reduce((prev,v)=>Math.max(prev,Number(v.amount)),0)
                            visible: count > 0
                            delegate: Column {
                                required property var modelData
                                width: 96; spacing: 3
                                BodyText { text: modelData.amount+" "+modelData.currency; font.pixelSize: 12; width: parent.width }
                                Item { width: parent.width; height: 58
                                    Rectangle { anchors.bottom: parent.bottom; width: parent.width-12; radius: 4; color: root.blue; height: trend.peak?parent.height*Number(modelData.amount)/trend.peak:0 }
                                }
                                MutedText { text: modelData.dated }
                            }
                        }
                        ListView {
                            id: valHistoryList
                            Layout.fillWidth: true; Layout.fillHeight: true; clip: true; spacing: 6
                            model: backend.extra.rates.concat(backend.extra.history)
                            delegate: Rectangle {
                                required property var modelData
                                width: valHistoryList.width; implicitHeight: histLbl.implicitHeight + 16; radius: 8
                                color: root.inner; border.width: 1; border.color: root.stroke
                                BodyText {
                                    id: histLbl
                                    anchors.fill: parent; anchors.margins: 8
                                    textFormat: Text.PlainText; wrapMode: Text.Wrap; font.pixelSize: 12
                                    text: modelData.dated+" · "+(modelData.code?"Kur 1 "+modelData.code+" = "+modelData.amount+" TL":modelData.country+" "+modelData.denomination+" "+modelData.unit+" · "+(modelData.kind==="purchase"?"Alış":"Tahmin")+" "+modelData.amount+" "+modelData.currency)+" · "+modelData.source+(modelData.code?"":"\n"+(modelData.grade_at_date||"Kondisyon bilinmiyor")+"  "+(modelData.grade_note||"")+"  ·  "+(modelData.converted===null?"Tarihsel kur eksik":modelData.converted+" "+backend.stats.base+(modelData.rate_day?" · Kur "+modelData.rate_day:"")))
                                }
                            }
                            Label { anchors.centerIn: parent; visible: valHistoryList.count === 0; text: "Henüz kur veya değerleme kaydı bulunmuyor."; color: root.muted }
                        }
                    }
                }
                Card {
                    ColumnLayout {
                        anchors.fill: parent; anchors.margins: 20; spacing: 12
                        Heading { text: "Koleksiyon istatistikleri"; font.pixelSize: 24 }
                        BodyText { text: "Ülke: "+backend.stats.countries+" · Eksik varyantı olan seri: "+backend.extra.incomplete+" · Tahmini değer: "+root.displayValue() }
                        BodyText { text: "Toplam fiziksel parça: "+backend.stats.total }
                        BodyText { text: "Banknot: "+backend.stats.banknotes }
                        Rectangle { Layout.fillWidth: true; height: 8; radius: 4; color: root.inner; Rectangle { height: parent.height; radius: 4; color: root.blue; width: backend.stats.total ? parent.width * Math.min(1, backend.stats.banknotes / backend.stats.total) : 0 } }
                        BodyText { text: "Madeni para: "+backend.stats.coins }
                        Rectangle { Layout.fillWidth: true; height: 8; radius: 4; color: root.inner; Rectangle { height: parent.height; radius: 4; color: root.gold; width: backend.stats.total ? parent.width * Math.min(1, backend.stats.coins / backend.stats.total) : 0 } }
                        ModernCombo {id:groupBy;model:["Ülke","Para birimi","Seriler"]}
                        ListView {
                            Layout.fillHeight:true;Layout.fillWidth:true;clip:true;spacing:6
                            model:groupBy.currentIndex===0?backend.extra.countries:groupBy.currentIndex===1?backend.extra.units:backend.extra.timeline
                            delegate:RowLayout {
                                required property var modelData
                                width:ListView.view.width
                                property var entries:backend.extra.catalog.filter(v=>v.series_id===modelData.id && !v.excluded)
                                property int n:modelData.id?entries.filter(v=>v.owned>0).length:modelData.total
                                property int d:modelData.id?entries.length:backend.stats.total
                                BodyText {Layout.preferredWidth:330;text:modelData.name||modelData.country+" · "+modelData.title}
                                Rectangle { Layout.fillWidth: true; height: 8; radius: 4; color: root.inner; Rectangle { height: parent.height; radius: 4; color: root.blue; width: d ? parent.width * Math.min(1, n / d) : 0 } }
                                BodyText {text:d?n+" / "+d:"—"}
                            }
                        }

                    }
                }
                Tools {
                    page:root.currentPage
                    onSetup:prefs.open()
                    onOpenSeries:function(ident){root.navigate("Dünya Paraları Atlası");backend.selectSeries(ident)}
                    onEdit:function(record,f,b){ root.openEditor(record);editor.front=f;editor.back=b }
                }

                // Dedicated Overview dashboard (index 5)
                ColumnLayout {
                    spacing: 12
                    Card {
                        Layout.fillWidth: true; implicitHeight: heroRow.implicitHeight + 32
                        RowLayout {
                            id: heroRow
                            anchors.fill: parent; anchors.margins: 16; spacing: 14
                            ColumnLayout {
                                Layout.fillWidth: true; spacing: 4
                                Heading { text: (backend.extra.name || "Monetra") + " — Genel Bakış"; font.pixelSize: 22 }
                                MutedText {
                                    text: (backend.stats.total || 0) > 0
                                          ? (backend.stats.countries || 0) + " ülkeden " + (backend.stats.total || 0) + " parça kayıtlı · " + (backend.extra.incomplete || 0) + " eksik seri takipte"
                                          : "Koleksiyonunuz henüz boş. İlk parçanızı ekleyerek veya Dünya Paraları Atlası’ndan başlayabilirsiniz."
                                    Layout.fillWidth: true
                                }
                            }
                            Action { text: "＋ Para ekle"; primary: true; onClicked: root.openEditor({}) }
                            Action { text: "Dünya Paraları Atlası"; onClicked: root.navigate("Dünya Paraları Atlası") }
                            Action { text: "Akıllı Tanıma"; onClicked: root.navigate("Akıllı Tanıma") }
                            Action { text: "Yedekle"; onClicked: root.navigate("Yedekleme ve Ayarlar") }
                        }
                    }
                    RowLayout {
                        Layout.fillWidth: true; Layout.fillHeight: true; spacing: 12
                        Card {
                            Layout.fillWidth: true; Layout.fillHeight: true
                            ColumnLayout {
                                anchors.fill: parent; anchors.margins: 16; spacing: 10
                                RowLayout {
                                    Layout.fillWidth: true
                                    Heading { text: "Son Eklenen Parçalar"; Layout.fillWidth: true }
                                    Action { text: "Tümünü gör →"; onClicked: root.navigate("Tüm Koleksiyon") }
                                }
                                ListView {
                                    id: recentList
                                    Layout.fillWidth: true; Layout.fillHeight: true; clip: true; spacing: 6
                                    model: (backend.items || []).slice(0, 6)
                                    delegate: Rectangle {
                                        required property var modelData
                                        width: recentList.width; height: 56; radius: 9
                                        color: recArea.containsMouse ? Qt.rgba(root.blue.r, root.blue.g, root.blue.b, 0.14) : root.inner
                                        border.width: 1; border.color: root.stroke
                                        RowLayout {
                                            anchors.fill: parent; anchors.leftMargin: 10; anchors.rightMargin: 12; spacing: 10
                                            Rectangle {
                                                Layout.preferredWidth: modelData.kind === "coin" ? 40 : 62
                                                Layout.preferredHeight: 38; radius: 6; color: root.panel; clip: true
                                                Image { anchors.fill: parent; source: modelData.front_url || ""; fillMode: Image.PreserveAspectFit; asynchronous: true }
                                                Label {
                                                    anchors.centerIn: parent; visible: !modelData.front_url
                                                    text: modelData.kind === "coin" ? "◉" : "▱"
                                                    color: modelData.kind === "coin" ? root.gold : root.green; font.pixelSize: 16
                                                }
                                            }
                                            ColumnLayout {
                                                Layout.fillWidth: true; spacing: 1
                                                BodyText { text: modelData.country + " · " + modelData.denomination + " " + modelData.currency; font.bold: true; Layout.fillWidth: true }
                                                MutedText { text: (modelData.kind_label || "") + (modelData.year ? " · " + modelData.year : "") + " · " + (modelData.condition || "Belirtilmedi"); Layout.fillWidth: true }
                                            }
                                            Label { text: modelData.quantity + " ad."; color: root.muted; font.pixelSize: 12 }
                                        }
                                        MouseArea {
                                            id: recArea; anchors.fill: parent; hoverEnabled: true; cursorShape: Qt.PointingHandCursor
                                            onClicked: { backend.select(modelData.id); root.navigate("Tüm Koleksiyon") }
                                        }
                                    }
                                    Column {
                                        anchors.centerIn: parent; spacing: 8
                                        visible: recentList.count === 0
                                        Label { anchors.horizontalCenter: parent.horizontalCenter; text: "Henüz koleksiyon kaydı yok."; color: root.muted; font.pixelSize: 14 }
                                        Action { anchors.horizontalCenter: parent.horizontalCenter; text: "İlk paranı ekle"; primary: true; onClicked: root.openEditor({}) }
                                    }
                                }
                            }
                        }
                        Card {
                            Layout.preferredWidth: Math.max(300, (root.width - 256) * 0.32); Layout.fillHeight: true
                            ColumnLayout {
                                anchors.fill: parent; anchors.margins: 16; spacing: 10
                                RowLayout {
                                    Layout.fillWidth: true
                                    Heading { text: "Ülke Dağılımı"; Layout.fillWidth: true }
                                    Action { text: "İstatistikler →"; onClicked: root.navigate("İstatistikler") }
                                }
                                Repeater {
                                    model: (backend.extra.countries || []).slice(0, 6)
                                    delegate: ColumnLayout {
                                        required property var modelData
                                        Layout.fillWidth: true; spacing: 4
                                        RowLayout {
                                            Layout.fillWidth: true
                                            BodyText { text: modelData.name; Layout.fillWidth: true }
                                            MutedText { text: modelData.total + " parça" }
                                        }
                                        Rectangle {
                                            Layout.fillWidth: true; height: 7; radius: 4; color: root.inner
                                            Rectangle {
                                                height: parent.height; radius: 4; color: root.blue
                                                width: backend.stats.total ? parent.width * Math.min(1, modelData.total / backend.stats.total) : 0
                                            }
                                        }
                                    }
                                }
                                Label {
                                    visible: !(backend.extra.countries || []).length
                                    text: "Parça ekledikçe ülke dağılımı burada oluşur."
                                    color: root.muted; wrapMode: Text.Wrap; Layout.fillWidth: true
                                }
                                Item { Layout.fillHeight: true }
                            }
                        }
                    }
                    RowLayout {
                        Layout.fillWidth: true; spacing: 12
                        Card {
                            Layout.fillWidth: true; Layout.preferredHeight: 88
                            RowLayout {
                                anchors.fill: parent; anchors.margins: 14; spacing: 12
                                ColumnLayout {
                                    Layout.fillWidth: true; spacing: 3
                                    MutedText { text: "Dünya Paraları Atlası" }
                                    Heading { text: (backend.extra.atlasCountries ? backend.extra.atlasCountries.length : 0) + " ülke · " + (backend.extra.timeline ? backend.extra.timeline.length : 0) + " seri" }
                                }
                                Action { text: "Atlas →"; onClicked: root.navigate("Dünya Paraları Atlası") }
                            }
                        }
                        Card {
                            Layout.fillWidth: true; Layout.preferredHeight: 88
                            RowLayout {
                                anchors.fill: parent; anchors.margins: 14; spacing: 12
                                ColumnLayout {
                                    Layout.fillWidth: true; spacing: 3
                                    MutedText { text: "İstek Listesi" }
                                    Heading { text: (backend.extra.wishes ? backend.extra.wishes.length : 0) + " bekleyen" }
                                }
                                Action { text: "Aç →"; onClicked: root.navigate("İstek Listesi") }
                            }
                        }
                        Card {
                            Layout.fillWidth: true; Layout.preferredHeight: 88
                            RowLayout {
                                anchors.fill: parent; anchors.margins: 14; spacing: 12
                                ColumnLayout {
                                    Layout.fillWidth: true; spacing: 3
                                    MutedText { text: "Tahmini Değer" }
                                    Heading { text: root.displayValue(); color: root.green }
                                }
                                Action { text: "Analiz →"; onClicked: root.navigate("Değer Analizi") }
                            }
                        }
                    }
                }
            }
            ProgressBar {indeterminate:true;visible:backend.extra.busy;Layout.fillWidth:true}
            Label { text: root.notice; color: root.ink; Layout.fillWidth: true; visible: root.notice.length>0; wrapMode: Text.WordWrap }
        }
    }

    Dialog {
        id: editor
        property var record: ({})
        property var more:[]
        property var removed:[]
        property url front: ""
        property url back: ""
        anchors.centerIn: parent
        width: Math.min(root.width-80,700); modal: true
        title: record.id?"Para kaydını düzenle":"Yeni para kaydı"
        closePolicy: backend.extra.busy?Popup.NoAutoClose:Popup.CloseOnEscape
        contentItem: ColumnLayout {
            spacing: 9
            RowLayout {
                Layout.fillWidth: true
                ModernField { id: countryField; placeholderText: "Ülke"; Layout.fillWidth: true; readOnly: !!editor.record.variant_id }
                ModernField { id: currencyField; placeholderText: "Para birimi"; Layout.fillWidth: true; readOnly: !!editor.record.variant_id }
            }
            RowLayout {
                Layout.fillWidth: true
                ModernField { id: denominationField; placeholderText: "Nominal değer"; Layout.fillWidth: true; readOnly: !!editor.record.variant_id }
                ModernCombo { id: typeField; model: ["Banknot","Madeni para"]; enabled: !editor.record.variant_id; Layout.fillWidth: true }
                ModernField { id: yearField; placeholderText: "Basım yılı (isteğe bağlı)"; Layout.fillWidth: true }
            }
            RowLayout {
                BodyText { text: "Adet" }
                SpinBox { id: quantityField; from: 1; to: 1000000; editable: true }
                ModernCombo {
                    id: conditionField
                    Layout.fillWidth: true
                    model: {
                        const options=["Belirtilmedi"].concat(typeField.currentIndex===1?backend.extra.grades.coin:backend.extra.grades.banknote)
                        const old=editor.record.condition
                        if(old && !options.includes(old)) options.push(old)
                        return options
                    }
                }
            }
            RowLayout {
                ModernField {id:serial;placeholderText:"Seri numarası";Layout.fillWidth:true}
                ModernField {id:mint;placeholderText:"Darphane";Layout.fillWidth:true}
            }
            RowLayout {
                ModernField {id:method;placeholderText:"Edinme yöntemi";Layout.fillWidth:true}
                ModernField {id:acquired;placeholderText:"Edinme tarihi (YYYY-AA-GG)";Layout.fillWidth:true}
            }
            TextArea { id: notesField; placeholderText: "Kişisel notlar"; Layout.fillWidth: true; Layout.preferredHeight: 65; wrapMode: TextEdit.Wrap }
            RowLayout {
                Layout.fillWidth: true
                Action { text: editor.front.toString()!==""?"Ön yüz seçildi":"Ön yüz seç"; Layout.fillWidth: true; onClicked: frontDialog.open() }
                Action { text: editor.back.toString()!==""?"Arka yüz seçildi":"Arka yüz seç"; Layout.fillWidth: true; onClicked: backDialog.open() }
            }
            RowLayout {
                Action {text:"Ek fotoğraflar ("+editor.more.length+")";onClicked:moreFiles.open()}
                ListView {
                    id:existing;orientation:ListView.Horizontal;clip:true;Layout.fillWidth:true;Layout.preferredHeight:60;spacing:8
                    model:editor.record.id?backend.gallery.filter(v=>editor.removed.indexOf(v.original)<0):[]
                    delegate:Row {
                        required property var modelData
                        Image {width:66;height:55;fillMode:Image.PreserveAspectFit;source:modelData.thumb;asynchronous:true
                            TapHandler {onTapped:{enlarged.source=modelData.url;zoom.open()}}}
                        Action {text:"×";onClicked:editor.removed=editor.removed.concat([modelData.original])}
                    }
                }
            }
            ProgressBar {visible:backend.extra.busy;indeterminate:true;Layout.fillWidth:true}
            MutedText { text: "Fotoğraflar yerel arşive kopyalanır; PNG, JPEG ve WebP desteklenir. Katalog eşleşmesi zorunlu değildir."; Layout.fillWidth: true }
            MutedText { text: root.notice; Layout.fillWidth: true; visible: root.notice.length>0 }
            RowLayout {
                Layout.alignment: Qt.AlignRight
                Action { text: "Vazgeç"; enabled:!backend.extra.busy; onClicked: editor.close() }
                Action {
                    text: "Kaydet"; primary: true;enabled:!backend.extra.busy
                    onClicked: {
                        backend.run("save",{record:{id:editor.record.id || "",variant_id:editor.record.variant_id || "",
                                     country:countryField.text,currency:currencyField.text,denomination:denominationField.text,
                                     kind:typeField.currentIndex===1?"coin":"banknote",year:yearField.text,
                                     serial:serial.text,mint:mint.text,method:method.text,acquired:acquired.text,quantity:quantityField.value,condition:conditionField.currentText,notes:notesField.text},
                                     front:editor.front.toString(),back:editor.back.toString(),more:editor.more,removed:editor.removed})
                    }
                }
            }
        }
    }
    Files.FileDialog {id:moreFiles;fileMode:Files.FileDialog.OpenFiles;title:"Ek fotoğraflar";nameFilters:["Fotoğraflar (*.jpg *.jpeg *.png *.webp)"];onAccepted:editor.more=Array.from(selectedFiles,x=>x.toString())}
    Files.FileDialog { id: frontDialog; title: "Ön yüz fotoğrafı"; nameFilters: ["Fotoğraflar (*.jpg *.jpeg *.png *.webp)"]; onAccepted: editor.front=selectedFile }
    Files.FileDialog { id: backDialog; title: "Arka yüz fotoğrafı"; nameFilters: ["Fotoğraflar (*.jpg *.jpeg *.png *.webp)"]; onAccepted: editor.back=selectedFile }
    Files.FileDialog { id: catalogDialog; title: "Katalog veri paketi"; nameFilters: ["JSON (*.json)"]; onAccepted: backend.run("catalog",{url:selectedFile.toString()}) }
    Dialog {
        id: zoom
        anchors.centerIn: parent; width: root.width*0.86; height: root.height*0.82; modal: true; title: "Para fotoğrafı"
        standardButtons: Dialog.Close
        Component.onCompleted: { const b = standardButton(Dialog.Close); if (b) b.text = "Kapat" }
        onOpened:{magnify.value=1;viewport.contentX=0;viewport.contentY=0}
        contentItem:ColumnLayout {
            Flickable {
                id:viewport;Layout.fillWidth:true;Layout.fillHeight:true;clip:true
                contentWidth:width*magnify.value;contentHeight:height*magnify.value
                Image { id: enlarged;width:viewport.contentWidth;height:viewport.contentHeight; fillMode: Image.PreserveAspectFit; asynchronous: true;autoTransform:true }
            }
            RowLayout {
                Action {text:"Sığdır";onClicked:magnify.value=1}
                Slider {id:magnify;from:1;to:6;value:1;Layout.fillWidth:true}
                BodyText {text:Math.round(magnify.value*100)+"%"}
            }
        }
    }
    Dialog {
        id: deleteDialog; width: 410
        anchors.centerIn: parent; modal: true; title: "Para kaydını sil"
        standardButtons: Dialog.Yes | Dialog.No
        Component.onCompleted: { const y = standardButton(Dialog.Yes); if (y) y.text = "Evet"; const n = standardButton(Dialog.No); if (n) n.text = "Hayır" }
        contentItem: BodyText { text: "Seçili kişisel koleksiyon kaydı silinsin mi?"; wrapMode: Text.WordWrap }
        onAccepted: { if (root.item.id) backend.remove(root.item.id) }
    }

    Files.FileDialog {
        id:exportFile; fileMode:Files.FileDialog.SaveFile;nameFilters:["Excel (*.xlsx)","PDF (*.pdf)","CSV (*.csv)"]
        defaultSuffix:["xlsx","pdf","csv"][selectedNameFilter.index]
        onAccepted:backend.run("report",{url:selectedFile.toString()})
    }
    Files.FolderDialog {
        id:locationPicker;title:"Koleksiyonun ve fotoğrafların kaydedileceği üst klasör"
        onAccepted:locationChoice.text=selectedFolder.toString()
    }
    Dialog {
        id:prefs;title:"Koleksiyon tercihleri";width:540;modal:true;anchors.centerIn:parent

        onOpened:{locationChoice.text="";collectionName.text=backend.extra.name;automatic.checked=backend.extra.auto;allowPhone.checked=backend.extra.phone_allowed;onlineRates.checked=backend.extra.auto_fx;baseUnit.currentIndex=Math.max(0,baseUnit.model.indexOf(backend.stats.base));darkOption.checked=backend.dark}
        ColumnLayout {
            width:parent.width
            ModernField {id:collectionName;placeholderText:"Koleksiyon adı";Layout.fillWidth:true}
            CheckBox {id:darkOption;text:"Koyu tema"}
            CheckBox {id:allowPhone;text:"QR kodla yerel telefon aktarımına izin ver"}
            CheckBox {id:automatic;text:"Günün ilk açılışında yedek al"}
            BodyText {text:"Toplamların gösterileceği para birimi"}
            ModernCombo {id:baseUnit;model:["TRY","EUR","USD","GBP","CHF","JPY","CAD","AUD","CNY","AZN"];Layout.fillWidth:true}
            CheckBox {id:onlineRates;text:"Açılışta günde bir ECB kurlarını güncelle"}
            MutedText {text:"Koleksiyon ve fotoğraf klasörü";Layout.fillWidth:true}
            RowLayout {
                ModernField {id:locationChoice;readOnly:true;placeholderText:backend.extra.location;Layout.fillWidth:true}
                Action {text:"Klasör seç";onClicked:locationPicker.open()}
            }
            MutedText {text:locationChoice.text?"Onayladığınızda koleksiyon ve fotoğraflar seçilen klasörün MonetraData alt klasörüne kopyalanır. Eski kopya ve yedekler yerinde kalır.":"Telefon aktarımı yalnızca QR oluşturduğunuzda açılır.";Layout.fillWidth:true}
            RowLayout {
                Layout.alignment:Qt.AlignRight
                Action {text:"Vazgeç";onClicked:prefs.reject()}
                Action {text:"Kaydet";primary:true;onClicked:prefs.accept()}
            }
        }
        onAccepted:{backend.setDark(darkOption.checked);backend.run("setup",{name:collectionName.text,auto:automatic.checked,phone_allowed:allowPhone.checked,base:baseUnit.currentText,auto_fx:onlineRates.checked});if(locationChoice.text)backend.run("relocate",{url:locationChoice.text})}
    }
    Dialog {
        id: cropDialog
        property string faceKey: ""
        property string previewUrl: ""
        title: "Fotoğrafı kırp"; width: 520; modal: true; anchors.centerIn: parent
        standardButtons: Dialog.Ok | Dialog.Cancel
        Component.onCompleted: { const o = standardButton(Dialog.Ok); if (o) o.text = "Kırp ve kaydet"; const c = standardButton(Dialog.Cancel); if (c) c.text = "İptal" }
        onOpened: { cropL.value = 0; cropT.value = 0; cropR.value = 100; cropB.value = 100 }
        ColumnLayout {
            width: parent.width; spacing: 8
            Rectangle {
                Layout.fillWidth: true; Layout.preferredHeight: 190; radius: 9
                color: root.inner; border.width: 1; border.color: root.stroke; clip: true
                Image { id: cropImg; anchors.fill: parent; anchors.margins: 6; source: cropDialog.previewUrl; fillMode: Image.PreserveAspectFit }
                Rectangle {
                    color: "transparent"; border.color: root.blue; border.width: 2
                    x: cropImg.x + cropImg.width * (cropL.value / 100)
                    y: cropImg.y + cropImg.height * (cropT.value / 100)
                    width: Math.max(4, cropImg.width * ((cropR.value - cropL.value) / 100))
                    height: Math.max(4, cropImg.height * ((cropB.value - cropT.value) / 100))
                }
            }
            RowLayout { MutedText { text: "Sol: %" + Math.round(cropL.value); Layout.preferredWidth: 74 } Slider { id: cropL; from: 0; to: 45; value: 0; Layout.fillWidth: true } }
            RowLayout { MutedText { text: "Üst: %" + Math.round(cropT.value); Layout.preferredWidth: 74 } Slider { id: cropT; from: 0; to: 45; value: 0; Layout.fillWidth: true } }
            RowLayout { MutedText { text: "Sağ: %" + Math.round(cropR.value); Layout.preferredWidth: 74 } Slider { id: cropR; from: 55; to: 100; value: 100; Layout.fillWidth: true } }
            RowLayout { MutedText { text: "Alt: %" + Math.round(cropB.value); Layout.preferredWidth: 74 } Slider { id: cropB; from: 55; to: 100; value: 100; Layout.fillWidth: true } }
            MutedText { text: "Özgün fotoğraf arşivde korunur; yeni kırpılmış kopya kaydedilir." }
        }
        onAccepted: if (root.item.id && cropDialog.faceKey) backend.cropPhoto(root.item.id, cropDialog.faceKey, Math.round(cropL.value), Math.round(cropT.value), Math.round(cropR.value), Math.round(cropB.value))
    }
    Dialog {
        id:wish;property var entry:({});title:"İstek listesine ekle";width:440;modal:true;anchors.centerIn:parent
        standardButtons:Dialog.Ok|Dialog.Cancel
        Component.onCompleted: { const o = standardButton(Dialog.Ok); if (o) o.text = "Kaydet"; const c = standardButton(Dialog.Cancel); if (c) c.text = "İptal" }
        onOpened:{budget.clear();wishNotes.clear();priority.currentIndex=1;wishCurrency.currentIndex=0}
        ColumnLayout {
            width:parent.width
            BodyText {text:wish.entry.title||""}
            RowLayout {
                Layout.fillWidth:true; spacing:8
                ModernField {id:budget;placeholderText:"Bütçe";Layout.fillWidth:true}
                ModernCombo {id:wishCurrency;model:["TRY","EUR","USD","GBP","CHF","JPY"];Layout.preferredWidth:96}
            }
            ModernCombo {id:priority;model:["Düşük","Normal","Yüksek"]}
            ModernField {id:wishNotes;placeholderText:"Notlar";Layout.fillWidth:true}
        }
        onAccepted:backend.run("wish",{id:entry.id,budget:budget.text,priority:priority.currentText,notes:[wishNotes.text.trim(),budget.text.trim()&&wishCurrency.currentText!=="TRY"?("Para birimi: "+wishCurrency.currentText):""].filter(Boolean).join(" · ")})
    }
    Dialog {
        id:variantInfo;property var entry:({});title:entry.title||"";width:550;modal:true;anchors.centerIn:parent
        property bool online: false
        property var personal: ({})
        property bool own: false
        property var faces: own ? personal : entry
        onOpened: personal=backend.atlasPhotos(entry.id||"")
        onClosed: {online=false;own=false;personal=({})}
        onEntryChanged: online=false
        standardButtons:Dialog.Close
        Component.onCompleted: { const b = standardButton(Dialog.Close); if (b) b.text = "Kapat" }
        ColumnLayout {
            width:parent.width
            Heading {text:root.series.title||""}
            Action {
                visible:!!variantInfo.personal.front || !!variantInfo.personal.back
                text:variantInfo.own?"Kataloğa dön":"Kendi fotoğraflarım"
                onClicked:{variantInfo.online=false;variantInfo.own=!variantInfo.own}
            }
            Action {
                visible:!variantInfo.own && !!variantInfo.entry.previewable
                text:variantInfo.online?"Görselleri gizle":"Çevrimiçi görüntüle"
                onClicked:variantInfo.online=!variantInfo.online
            }
            RowLayout {
                visible:variantInfo.online
                Repeater {
                    model:variantInfo.online ? variantInfo.entry.external : []
                    Item {
                        Layout.preferredWidth:variantInfo.entry.external.length===1?490:245
                        Layout.preferredHeight:125
                        Image {
                            id:remoteImage
                            anchors.fill:parent
                            source:modelData
                            asynchronous:true
                            fillMode:Image.PreserveAspectFit
                            TapHandler {
                                enabled:remoteImage.status===Image.Ready
                                onTapped:{enlarged.source=remoteImage.source;zoom.open()}
                            }
                        }
                        MutedText {
                            anchors.centerIn:parent
                            visible:remoteImage.status!==Image.Ready
                            text:remoteImage.status===Image.Error?"Görsel yüklenemedi":"Yükleniyor…"
                        }
                    }
                }
            }
            RowLayout {
                visible:!!variantInfo.faces.front || !!variantInfo.faces.back
                Repeater {
                    model:["front","back"]
                    Image {
                        Layout.preferredWidth:245;Layout.preferredHeight:125
                        asynchronous:true;source:variantInfo.faces[modelData]||"";fillMode:Image.PreserveAspectFit
                        TapHandler {enabled:!!variantInfo.faces[modelData];onTapped:{enlarged.source=variantInfo.faces[modelData+"_original"]||variantInfo.faces[modelData]||"";zoom.open()}}
                    }
                }
            }
            RowLayout {
                visible:!variantInfo.own && !!variantInfo.entry.external?.length
                Repeater {
                    model:variantInfo.entry.external||[]
                    Action {text:variantInfo.entry.external?.length===1?(modelData.startsWith("https://en.numista.com/")?"Numista · örnek baskı ↗":(variantInfo.entry.previewable?"Görsel ↗":"Resmî merkez bankası sayfası ↗")):index===0?"Ön yüz ↗":"Arka yüz ↗";onClicked:Qt.openUrlExternally(modelData)}
                }
            }
            RowLayout {
                visible:!variantInfo.own && !!variantInfo.entry.license_url
                Action {text:"Ön yüz ↗";onClicked:Qt.openUrlExternally(variantInfo.entry.front_source)}
                Action {text:"Arka yüz ↗";onClicked:Qt.openUrlExternally(variantInfo.entry.back_source)}
                Action {visible:!variantInfo.own && !!variantInfo.entry.back_rights && variantInfo.entry.back_rights!==variantInfo.entry.license_url;text:"Arka lisans ↗";onClicked:Qt.openUrlExternally(variantInfo.entry.back_rights)}
                Action {text:"Lisans ↗";onClicked:Qt.openUrlExternally(variantInfo.entry.license_url)}
            }
            MutedText {text:(variantInfo.entry.credit||"")+"  "+(variantInfo.entry.license||"");textFormat:Text.PlainText;Layout.fillWidth:true;visible:!variantInfo.own && !!variantInfo.entry.credit}
            ScrollView {Layout.fillWidth:true;Layout.preferredHeight:108;visible:!!variantInfo.entry.facts
                TextArea {text:variantInfo.entry.facts||"";readOnly:true;wrapMode:TextEdit.Wrap;textFormat:TextEdit.PlainText}
            }
            Action {visible:!!variantInfo.entry.detail_url;text:"Ayrıntı kaynağı";onClicked:Qt.openUrlExternally(variantInfo.entry.detail_url)}
            BodyText {text:root.series.issuer||"İhraç kurumu bilinmiyor"}
            BodyText {text:(backend.extra.atlas_day||"Bugün")+" · "+(variantInfo.entry.status||"")}
            BodyText {text:"İhraç "+(variantInfo.entry.issue_date||"—")+"   Son geçerli gün "+(variantInfo.entry.legal_until||"—")}
            BodyText {text:"Değişim sonu "+(variantInfo.entry.exchange_until||"—")+"   Katalog "+(variantInfo.entry.catalog_number||"—")}
            MutedText {text:variantInfo.entry.description||root.series.description||"";Layout.fillWidth:true;textFormat:Text.PlainText}
            Action {
                text:variantInfo.entry.excluded?"Seri hedefine geri al":"Seri hedefinden çıkar"
                onClicked:{backend.run("exclude",{id:variantInfo.entry.id,excluded:!variantInfo.entry.excluded});variantInfo.close()}
            }
            Action {text:"Kaynağı aç · "+(variantInfo.entry.checked_on||"");onClicked:Qt.openUrlExternally(variantInfo.entry.source_url)}
        }
    }

    Dialog {
        id:advanced;width:450;anchors.centerIn:parent;modal:true;title:"Birlikte filtrele"
        property bool hasFilters:false
        function clearFilters(){ for (let field of [fc,fu,fd,fy,fs,ft,fg])field.clear();hasFilters=false;backend.narrow({}) }
        standardButtons:Dialog.Ok|Dialog.Cancel
        Component.onCompleted: { const o = standardButton(Dialog.Ok); if (o) o.text = "Kaydet"; const c = standardButton(Dialog.Cancel); if (c) c.text = "İptal" }
        ColumnLayout {
            width:parent.width
            ModernField {id:fc;placeholderText:"Ülke";Layout.fillWidth:true}
            ModernField {id:fu;placeholderText:"Birim";Layout.fillWidth:true}
            ModernField {id:fd;placeholderText:"Değer";Layout.fillWidth:true}
            ModernField {id:fy;placeholderText:"Yıl";Layout.fillWidth:true}
            ModernField {id:fs;placeholderText:"Seri";Layout.fillWidth:true}
            ModernField {id:ft;placeholderText:"Tedavül durumu";Layout.fillWidth:true}
            ModernField {id:fg;placeholderText:"Kondisyon";Layout.fillWidth:true}
            Action {text:"Filtreleri kaldır";onClicked:{advanced.clearFilters();advanced.close()}}
        }
        onAccepted:{hasFilters=true;backend.narrow({country:fc.text,currency:fu.text,denomination:fd.text,year:fy.text,series:fs.text,status:ft.text,condition:fg.text})}
    }
    Dialog {
        id:linkDialog;width:580;anchors.centerIn:parent;modal:true;title:"Katalog bağlantısı"
        standardButtons:Dialog.Ok|Dialog.Cancel
        Component.onCompleted: { const o = standardButton(Dialog.Ok); if (o) o.text = "Kaydet"; const c = standardButton(Dialog.Cancel); if (c) c.text = "İptal" }
        onOpened:choices.currentIndex=0
        ColumnLayout {
            width:parent.width
            MutedText {text:"Aynı tür ve değerdeki kayıtlardan birini seçin. Ülke ve birim seçilen kayda göre güncellenecek.";Layout.fillWidth:true}
            ModernCombo {
                id:choices;Layout.fillWidth:true;textRole:"label"
                model:[{label:"Bağlantıyı kaldır",id:""}].concat(backend.extra.catalog.filter(v=>v.kind===root.item.kind && v.denomination===root.item.denomination))
            }
        }
        onAccepted:backend.run("link",{item:root.item.id,variant:choices.model[choices.currentIndex].id})
    }

    Dialog {
        id:remote; title:"Numista · Çevrimiçi katalog";modal:true;anchors.centerIn:parent;width:Math.min(root.width-70,820);height:Math.min(root.height-60,670)
        property var responseData:backend.extra.online
        function requestPage(page){backend.run("online",{query:remoteQuery.text,category:remoteKind.currentIndex?"coin":"banknote",page:page})}
        contentItem:ColumnLayout {
            MutedText {Layout.fillWidth:true;text:"Yalnızca yazdığınız sorgu, tür ve sayfa Numista’ya iletilir. API anahtarınızın kotası kullanılır. Sonuçlar otomatik kaydedilmez."}
            RowLayout {
                ModernField {id:remoteQuery;Layout.fillWidth:true;placeholderText:"Örn. Azerbaijan 20 manat";maximumLength:120}
                ModernCombo {id:remoteKind;model:["Banknot","Madeni para"]}
                Action {primary:true;text:"Ara";enabled:!backend.extra.busy && remoteQuery.text.trim().length>0;onClicked:remote.requestPage(1)}
            }
            ProgressBar {visible:backend.extra.busy;indeterminate:true;Layout.fillWidth:true}
            MutedText {text:root.notice;Layout.fillWidth:true}
            BodyText {text:remote.responseData.query?remote.responseData.query+" · "+remote.responseData.total+" sonuç":"";Layout.fillWidth:true}
            ListView {
                id:onlineRows;model:remote.responseData.rows||[];clip:true;Layout.fillWidth:true;Layout.fillHeight:true;spacing:8
                delegate:RowLayout {
                    required property var modelData
                    width:onlineRows.width
                    ColumnLayout {
                        Layout.fillWidth:true
                        BodyText {text:modelData.title;Layout.fillWidth:true}
                        MutedText {text:modelData.issuer+" · "+modelData.years+" · N° "+modelData.id;Layout.fillWidth:true}
                    }
                    Action {text:"Numista’da aç";onClicked:Qt.openUrlExternally(modelData.url)}
                }
            }
            RowLayout {
                enabled:!backend.extra.busy && remoteQuery.text===remote.responseData.query && remote.responseData.category===(remoteKind.currentIndex?"coin":"banknote")
                Action {text:"Önceki";enabled:remote.responseData.page>1;onClicked:remote.requestPage(remote.responseData.page-1)}
                BodyText {text:"Sayfa "+(remote.responseData.page||1)}
                Action {text:"Sonraki";enabled:remote.responseData.page*20<remote.responseData.total;onClicked:remote.requestPage(remote.responseData.page+1)}
                Item {Layout.fillWidth:true}
            }
            Action {text:"Kapat";onClicked:remote.close()}
        }
    }
}
