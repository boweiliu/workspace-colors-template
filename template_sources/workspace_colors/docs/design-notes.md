# Design and verification notes

The browser preview changes only a sample window. Confirm sends a validated six-digit color to the app from its own origin. Studio's authenticated owner can apply it. The app writes a theme with a fixed identifier and asks Studio to make it the default. The style files are staged beside the theme catalog so Studio cannot read a partially written file. Accent text colors are darkened when needed and the original swatch stays visible in the taskbar trim.

Using Studio's built-in theme endpoint allowed the taskbar and theme-aware apps to change without patching or rebuilding the shell. A browser check loaded the custom stylesheet through Studio's theme reader, confirmed the CSS values, reloaded the picker and saw its saved color, then restored Periwinkle Indigo. A separate browser check verified Chat can receive a new theme without reloading. The Workspace Colors app keeps its own control styles; its frame follows the shell theme.

There are no stored credentials, account links, or private sample data. The demo avatar is the public Studio heart-bubble asset.
