import QtQuick 2.0
import calamares.slideshow 1.0

Presentation {
    id: presentation

    Rectangle {
        anchors.fill: parent
        color: "#1e1e1e"
        z: -1
    }

    Timer {
        id: advanceTimer
        interval: 12000
        running: presentation.activatedInCalamares
        repeat: true
        onTriggered: presentation.goToNextSlide()
    }

    Slide {
        Column {
            anchors.centerIn: parent
            spacing: 18
            width: parent.width * 0.8

            Image {
                source: "forest-linux-stacked-dark.svg"
                width: 240
                height: 175
                fillMode: Image.PreserveAspectFit
                anchors.horizontalCenter: parent.horizontalCenter
            }

            Text {
                text: qsTr("A lightweight, Wayland-native Linux desktop.")
                color: "#b8b8b8"
                font.pixelSize: 15
                wrapMode: Text.WordWrap
                width: parent.width
                horizontalAlignment: Text.Center
            }
        }
    }

    Slide {
        Column {
            anchors.centerIn: parent
            spacing: 12
            width: parent.width * 0.75

            Text {
                text: qsTr("Forest Desktop & Biome Compositor")
                color: "#64aa64"
                font.pixelSize: 22
                font.bold: true
                width: parent.width
                horizontalAlignment: Text.Center
            }

            Text {
                text: qsTr("Modular Qt6 desktop shell paired with a wlroots-based Wayland compositor — fast, clean, and stays out of your way.")
                color: "#d0d0d0"
                font.pixelSize: 15
                wrapMode: Text.WordWrap
                width: parent.width
                horizontalAlignment: Text.Center
            }
        }
    }

    Slide {
        Column {
            anchors.centerIn: parent
            spacing: 12
            width: parent.width * 0.75

            Text {
                text: qsTr("Themeable by Design")
                color: "#64aa64"
                font.pixelSize: 22
                font.bold: true
                width: parent.width
                horizontalAlignment: Text.Center
            }

            Text {
                text: qsTr("Customize panels, menus, window frames, and system dialogs with Qt stylesheets.")
                color: "#d0d0d0"
                font.pixelSize: 15
                wrapMode: Text.WordWrap
                width: parent.width
                horizontalAlignment: Text.Center
            }
        }
    }

    Slide {
        Column {
            anchors.centerIn: parent
            spacing: 12
            width: parent.width * 0.75

            Text {
                text: qsTr("Built on Fedora")
                color: "#64aa64"
                font.pixelSize: 22
                font.bold: true
                width: parent.width
                horizontalAlignment: Text.Center
            }

            Text {
                text: qsTr("Up-to-date packages, tested updates, and full access to the Fedora software ecosystem.")
                color: "#d0d0d0"
                font.pixelSize: 15
                wrapMode: Text.WordWrap
                width: parent.width
                horizontalAlignment: Text.Center
            }
        }
    }

    function onActivate() {
        presentation.currentSlide = 0
    }

    function onLeave() {}
}
