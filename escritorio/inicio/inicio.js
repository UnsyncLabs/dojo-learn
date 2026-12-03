// SPDX-License-Identifier: MIT
// Copyright (C) 2026 Joshua Garcia Nieves (Y0shm4st3r)
// Escrito con Claude (Opus 5.5)
// This start screen stays in the window history under the app. If the back
// button brings the user here while Dojo is already open, go forward again.
function backToApp(event) {
  const entry = performance.getEntriesByType("navigation")[0];
  if (event.persisted || (entry && entry.type === "back_forward")) history.forward();
}
addEventListener("pageshow", backToApp);
