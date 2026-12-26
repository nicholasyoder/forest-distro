import io.calamares.ui 1.0
import io.calamares.core 1.0

import QtQuick 2.3
import QtQuick.Layouts 1.3

Rectangle {
    id: sideBar
    color: Branding.styleString(Branding.SidebarBackground)
    anchors.fill: parent

    // Subtle right divider matching Forest Dark's mid border.
    Rectangle {
        width: 1
        color: "#282828"
        anchors.top: parent.top
        anchors.bottom: parent.bottom
        anchors.right: parent.right
    }

    ColumnLayout {
        anchors.fill: parent
        anchors.rightMargin: 1
        spacing: 2

        Image {
            id: logo
            Layout.topMargin: 24
            Layout.bottomMargin: 22
            Layout.alignment: Qt.AlignHCenter | Qt.AlignTop
            Layout.preferredWidth: 72
            Layout.preferredHeight: 72
            source: "forest-linux-emblem.svg"
            sourceSize.width: 144
            sourceSize.height: 144
            fillMode: Image.PreserveAspectFit
            smooth: true
        }

        Repeater {
            model: ViewManager
            Rectangle {
                property bool isCurrent: index === ViewManager.currentStepIndex
                Layout.leftMargin: 10
                Layout.rightMargin: 10
                Layout.fillWidth: true
                Layout.preferredHeight: 32
                radius: 3
                color: isCurrent
                    ? Branding.styleString(Branding.SidebarBackgroundCurrent)
                    : "transparent"

                Text {
                    anchors.verticalCenter: parent.verticalCenter
                    anchors.left: parent.left
                    anchors.leftMargin: 12
                    anchors.right: parent.right
                    anchors.rightMargin: 10
                    elide: Text.ElideRight
                    font.pointSize: 10
                    font.bold: parent.isCurrent
                    color: parent.isCurrent
                        ? Branding.styleString(Branding.SidebarTextCurrent)
                        : Branding.styleString(Branding.SidebarText)
                    text: display
                }
            }
        }

        Item {
            Layout.fillHeight: true
        }

        RowLayout {
            Layout.fillWidth: true
            Layout.leftMargin: 10
            Layout.rightMargin: 10
            Layout.bottomMargin: 10
            spacing: 6

            Rectangle {
                Layout.fillWidth: true
                Layout.preferredHeight: 28
                radius: 3
                color: aboutMouse.containsMouse ? "#464646" : "#323232"
                border.color: "#464646"
                border.width: 1

                Text {
                    anchors.centerIn: parent
                    text: qsTr("About")
                    color: "#e6e6e6"
                    font.pointSize: 9
                }

                MouseArea {
                    id: aboutMouse
                    anchors.fill: parent
                    hoverEnabled: true
                    cursorShape: Qt.PointingHandCursor
                    onClicked: debug.about()
                }
            }

            Rectangle {
                visible: debug.enabled
                Layout.fillWidth: true
                Layout.preferredHeight: 28
                radius: 3
                color: debugMouse.containsMouse ? "#464646" : "#323232"
                border.color: "#464646"
                border.width: 1

                Text {
                    anchors.centerIn: parent
                    text: qsTr("Debug")
                    color: "#e6e6e6"
                    font.pointSize: 9
                }

                MouseArea {
                    id: debugMouse
                    anchors.fill: parent
                    hoverEnabled: true
                    cursorShape: Qt.PointingHandCursor
                    onClicked: debug.toggle()
                }
            }
        }
    }
}
