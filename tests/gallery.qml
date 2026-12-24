import QtQuick
import QtQuick.Layouts
import QtQuick.Controls as QQC2
import org.kde.kirigami as Kirigami

/** Every QtQuick control in a window, some of them in more than one state. */
Kirigami.ApplicationWindow {
    id: window
    title: "Galería de QML: " + (control.background?.toString() ?? "").replace(/_QML.*/, "")
    width: 1000
    height: 720
    visible: true

    pageStack.initialPage: Kirigami.Page {
        title: "Controles"
        actions: [
            Kirigami.Action { text: "Nuevo"; icon.name: "document-new" },
            Kirigami.Action { text: "Buscar"; icon.name: "edit-find" }
        ]

        RowLayout {
            anchors.fill: parent
            spacing: Kirigami.Units.gridUnit

            ColumnLayout {
                Layout.alignment: Qt.AlignTop
                Layout.fillWidth: true

                RowLayout {
                    QQC2.Button { id: control; text: "Normal" }
                    QQC2.Button { text: "Resaltado"; highlighted: true }
                    QQC2.Button { text: "Pulsado"; checkable: true; checked: true }
                    QQC2.Button { text: "Apagado"; enabled: false }
                }
                RowLayout {
                    QQC2.ToolButton { text: "Barra"; icon.name: "view-grid" }
                    QQC2.ToolButton { text: "Elegido"; checkable: true; checked: true }
                    QQC2.Button { text: "Plano"; flat: true }
                    QQC2.RoundButton { icon.name: "list-add" }
                }
                QQC2.TextField { Layout.fillWidth: true; text: "Con el foco"; focus: true }
                QQC2.TextField { Layout.fillWidth: true; placeholderText: "Buscar…" }
                QQC2.ComboBox { Layout.fillWidth: true; model: ["Primera opción", "Segunda"] }
                QQC2.SpinBox { value: 42 }
                QQC2.CheckBox { text: "Sin marcar" }
                QQC2.CheckBox { text: "Marcada"; checked: true }
                QQC2.CheckBox { text: "Parcial"; tristate: true; checkState: Qt.PartiallyChecked }
                RowLayout {
                    QQC2.RadioButton { text: "Una"; checked: true }
                    QQC2.RadioButton { text: "Otra" }
                }
                RowLayout {
                    QQC2.Switch { text: "Encendido"; checked: true }
                    QQC2.Switch { text: "Apagado" }
                    QQC2.Switch { text: "Sin uso"; checked: true; enabled: false }
                }
                QQC2.Slider { Layout.fillWidth: true; value: 0.4 }
                QQC2.ProgressBar { Layout.fillWidth: true; value: 0.6 }
                Kirigami.InlineMessage { Layout.fillWidth: true; visible: true; text: "Un aviso dentro de la página" }
            }
            ColumnLayout {
                Layout.fillWidth: true
                Layout.alignment: Qt.AlignTop

                QQC2.TabBar {
                    Layout.fillWidth: true
                    QQC2.TabButton { text: "General" }
                    QQC2.TabButton { text: "Avanzado" }
                }
                QQC2.ScrollView {
                    Layout.fillWidth: true
                    Layout.preferredHeight: 260
                    background: null
                    ListView {
                        model: 14
                        currentIndex: 2
                        clip: true
                        delegate: QQC2.ItemDelegate {
                            required property int index
                            width: ListView.view.width
                            text: "Elemento " + index
                            icon.name: "folder"
                            highlighted: ListView.isCurrentItem
                        }
                    }
                }
                // Writes on its own over the background of the style, like the sidebar of System Monitor.
                QQC2.ItemDelegate {
                    id: own
                    Layout.fillWidth: true
                    highlighted: true
                    text: "Texto propio elegido"
                    contentItem: Kirigami.TitleSubtitle {
                        title: own.text
                        subtitle: "También debe leerse sin el foco"
                        selected: own.highlighted
                    }
                }
                QQC2.GroupBox {
                    Layout.fillWidth: true
                    title: "Grupo"
                    QQC2.CheckBox { text: "Opción" }
                }
                Kirigami.Chip { text: "Etiqueta" }
            }
        }
    }
}
