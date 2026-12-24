import QtQuick
import QtQuick.Layouts
import QtQuick.Controls as QQC2
import org.kde.kirigami as Kirigami

/** Every QtQuick control in a window, some of them in more than one state. */
Kirigami.ApplicationWindow {
    id: window
    title: "QML gallery: " + (control.background?.toString() ?? "").replace(/_QML.*/, "")
    width: 1000
    height: 720
    visible: true

    pageStack.initialPage: Kirigami.Page {
        title: "Controls"
        actions: [
            Kirigami.Action { text: "New"; icon.name: "document-new" },
            Kirigami.Action { text: "Search"; icon.name: "edit-find" }
        ]

        RowLayout {
            anchors.fill: parent
            spacing: Kirigami.Units.gridUnit

            ColumnLayout {
                Layout.alignment: Qt.AlignTop
                Layout.fillWidth: true

                RowLayout {
                    QQC2.Button { id: control; text: "Normal" }
                    QQC2.Button { text: "Highlighted"; highlighted: true }
                    QQC2.Button { text: "Pressed"; checkable: true; checked: true }
                    QQC2.Button { text: "Disabled"; enabled: false }
                }
                RowLayout {
                    QQC2.ToolButton { text: "Bar"; icon.name: "view-grid" }
                    QQC2.ToolButton { text: "Selected"; checkable: true; checked: true }
                    QQC2.Button { text: "Flat"; flat: true }
                    QQC2.RoundButton { icon.name: "list-add" }
                }
                QQC2.TextField { Layout.fillWidth: true; text: "Focused"; focus: true }
                QQC2.TextField { Layout.fillWidth: true; placeholderText: "Search…" }
                QQC2.ComboBox { Layout.fillWidth: true; model: ["First option", "Second"] }
                QQC2.SpinBox { value: 42 }
                QQC2.CheckBox { text: "Unchecked" }
                QQC2.CheckBox { text: "Checked"; checked: true }
                QQC2.CheckBox { text: "Partial"; tristate: true; checkState: Qt.PartiallyChecked }
                RowLayout {
                    QQC2.RadioButton { text: "One"; checked: true }
                    QQC2.RadioButton { text: "Another" }
                }
                RowLayout {
                    QQC2.Switch { text: "On"; checked: true }
                    QQC2.Switch { text: "Disabled" }
                    QQC2.Switch { text: "Disabled"; checked: true; enabled: false }
                }
                QQC2.Slider { Layout.fillWidth: true; value: 0.4 }
                QQC2.ProgressBar { Layout.fillWidth: true; value: 0.6 }
                Kirigami.InlineMessage { Layout.fillWidth: true; visible: true; text: "A message inside the page" }
            }
            ColumnLayout {
                Layout.fillWidth: true
                Layout.alignment: Qt.AlignTop

                QQC2.TabBar {
                    Layout.fillWidth: true
                    QQC2.TabButton { text: "General" }
                    QQC2.TabButton { text: "Advanced" }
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
                            text: "Item " + index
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
                    text: "Own text, selected"
                    contentItem: Kirigami.TitleSubtitle {
                        title: own.text
                        subtitle: "It must also be readable without focus"
                        selected: own.highlighted
                    }
                }
                QQC2.GroupBox {
                    Layout.fillWidth: true
                    title: "Group"
                    QQC2.CheckBox { text: "Option" }
                }
                Kirigami.Chip { text: "Label" }
            }
        }
    }
}
