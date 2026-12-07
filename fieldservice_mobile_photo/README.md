# Field Service Mobile Photo

On phones and tablets two large buttons are shown directly under the Solution
field of a work order: **Take photo** ("Foto nemen") and **Choose photos**
("Foto's kiezen"). The PC view is unchanged.

- Take photo opens the camera directly (`capture="environment"`); the phone
  asks for camera permission the first time. Chrome on Android 14+ shows no
  camera in its photo picker for `accept="image/*"`, hence a separate button.
- Choose photos opens the gallery; several pictures can be selected at once.
- Each photo is shrunk on the phone (longest side 1600 px, JPEG) before upload.
- The order is saved first, then every photo is stored as an attachment of the
  order and added as an image at the end of the Solution text.
- The order report (fieldservice_print_workorder) prints these images like
  images inserted with the editor.

Phones are detected by the web client of fieldservice_locomotive_mobile
(`fsm_mobile_scroll` context). After installing, reload the page on the phone.
