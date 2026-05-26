from AppKit import NSApplication, NSApplicationActivationPolicyAccessory
from app import AsrApp

if __name__ == "__main__":
    NSApplication.sharedApplication().setActivationPolicy_(
        NSApplicationActivationPolicyAccessory
    )
    AsrApp().run()