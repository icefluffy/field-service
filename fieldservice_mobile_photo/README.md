# Field Service Mobile Photo

On phones and tablets a large **Add photo** button ("Foto toevoegen") is shown
directly under the Solution field of a work order. The PC view is unchanged.

- The button opens the phone's own chooser: take a photo with the camera or
  pick existing pictures (several at once). No `capture` attribute is used,
  so the gallery stays available.
- Each photo is shrunk on the phone (longest side 1600 px, JPEG) before upload.
- The order is saved first, then every photo is stored as an attachment of the
  order and added as an image at the end of the Solution text.
- The order report (fieldservice_print_workorder) prints these images like
  images inserted with the editor.

Phones are detected by the web client of fieldservice_locomotive_mobile
(`fsm_mobile_scroll` context). After installing, reload the page on the phone.
