/* ==========================================================================
   Letter editor (create/edit page).

   - Relabels the "Special date" field for the chosen letter type.
   - Edits the reasons, timeline and questions lists (add / remove / reorder).
     Each list lives as JSON in a hidden form field (see LetterForm in
     letter/forms.py), which the server validates and saves.
   - Uploads media with fetch, since the upload endpoint answers with JSON.
   ========================================================================== */
(function () {
  "use strict";

  // Build an element. Strings become text nodes, never HTML.
  function h(tag, props, ...children) {
    const el = document.createElement(tag);
    for (const [key, value] of Object.entries(props || {})) {
      if (value === null || value === undefined || value === false) continue;
      if (key === "class") el.className = value;
      else if (key === "value") el.value = value;
      else if (key === "checked") el.checked = value;
      else if (key.startsWith("on")) el.addEventListener(key.slice(2).toLowerCase(), value);
      else el.setAttribute(key, value === true ? "" : value);
    }
    for (const child of children.flat()) {
      if (child === null || child === undefined || child === false) continue;
      el.append(child instanceof Node ? child : String(child));
    }
    return el;
  }

  /* ------------------------------------------------------------------------
     "Special date" field per letter type
     ------------------------------------------------------------------------ */
  const DATE_FIELD_BY_TYPE = {
    LOVE: { label: "Date you got together", help: "Optional. Shows a live \"time together\" counter on the last screen." },
    ANNIVERSARY: { label: "Anniversary date", help: "Optional. Shows a live \"time together\" counter on the last screen." },
    BIRTHDAY: { label: "Their birthday", help: "Optional. Shows a countdown to their next birthday (and the age they're turning, if you include the real year)." },
    SORRY: null,
    OTHER: { label: "Special date", help: "Optional. Shows a live counter since this date (or a countdown if it's in the future)." },
  };

  const typeSelect = document.getElementById("id_letter_type");
  const dateRow = document.getElementById("field-anniversary_date");
  if (typeSelect && dateRow) {
    const label = dateRow.querySelector("label");
    const help = document.getElementById("help-anniversary_date");
    const update = () => {
      const copy = DATE_FIELD_BY_TYPE[typeSelect.value];
      dateRow.hidden = !copy;
      if (!copy) return;
      if (label) label.textContent = copy.label + ":";
      if (help) help.textContent = copy.help;
    };
    typeSelect.addEventListener("change", update);
    update();
  }

  /* ------------------------------------------------------------------------
     List editors
     ------------------------------------------------------------------------ */
  function textInput(props, onInput) {
    return h("input", { type: "text", class: "field-input", ...props, onInput: e => onInput(e.target.value) });
  }

  function textArea(props, onInput) {
    return h("textarea", { class: "field-input", rows: "2", ...props, onInput: e => onInput(e.target.value) });
  }

  function listEditor(container, config) {
    const input = document.getElementById(container.dataset.input);
    let items = [];
    try {
      items = JSON.parse(input.value || "[]");
    } catch (err) {
      items = [];
    }
    if (!Array.isArray(items)) items = [];
    if (items.length === 0 && config.startWithOne) items.push(config.blank());

    const sync = () => { input.value = JSON.stringify(items); };

    const render = () => {
      sync();
      const rows = items.map((item, i) => {
        const update = patch => { Object.assign(item, patch); sync(); };
        const tools = h("div", { class: "row span-all" },
          h("button", { type: "button", class: "btn btn-ghost btn-sm", disabled: i === 0, "aria-label": "Move up",
            onClick: () => { [items[i - 1], items[i]] = [items[i], items[i - 1]]; render(); } }, "↑"),
          h("button", { type: "button", class: "btn btn-ghost btn-sm", disabled: i === items.length - 1, "aria-label": "Move down",
            onClick: () => { [items[i], items[i + 1]] = [items[i + 1], items[i]]; render(); } }, "↓"),
          h("button", { type: "button", class: "btn btn-ghost btn-sm btn-danger-text",
            onClick: () => { items.splice(i, 1); render(); } }, "Remove")
        );
        return config.renderItem(item, i, update, render, tools);
      });

      container.replaceChildren(
        ...(items.length === 0 && config.emptyText ? [h("p", { class: "empty-note" }, config.emptyText)] : []),
        ...rows,
        h("button", { type: "button", class: "btn btn-outline", onClick: () => { items.push(config.blank()); render(); } }, config.addLabel)
      );
    };
    render();
  }

  const editors = {
    reasons: {
      addLabel: "+ Add a reason",
      startWithOne: true,
      blank: () => ({ icon: "✨", title: "", description: "" }),
      renderItem: (item, i, update, render, tools) => h("div", { class: "item item-grid-2" },
        textInput({ value: item.icon, maxlength: "20", "aria-label": `Reason ${i + 1} icon` }, v => update({ icon: v })),
        textInput({ value: item.title, placeholder: "Title", maxlength: "255", "aria-label": `Reason ${i + 1} title` }, v => update({ title: v })),
        textArea({ value: item.description, placeholder: "Description", class: "field-input span-all", "aria-label": `Reason ${i + 1} description` }, v => update({ description: v })),
        tools
      ),
    },

    timeline: {
      addLabel: "+ Add an event",
      emptyText: "No events yet. The story step is skipped until you add one.",
      blank: () => ({ icon: "💞", date_label: "", title: "", description: "" }),
      renderItem: (item, i, update, render, tools) => h("div", { class: "item item-grid-3" },
        textInput({ value: item.icon, maxlength: "20", "aria-label": `Event ${i + 1} icon` }, v => update({ icon: v })),
        textInput({ value: item.date_label, placeholder: "June 2023", maxlength: "100", "aria-label": `Event ${i + 1} date` }, v => update({ date_label: v })),
        textInput({ value: item.title, placeholder: "We Met", maxlength: "255", "aria-label": `Event ${i + 1} title` }, v => update({ title: v })),
        textArea({ value: item.description, placeholder: "What happened", class: "field-input span-all", "aria-label": `Event ${i + 1} description` }, v => update({ description: v })),
        tools
      ),
    },

    questions: {
      addLabel: "+ Add a question",
      emptyText: "No questions yet. The Q&A step is skipped until you add one.",
      blank: () => ({ question: "", options: ["", ""], is_quiz: false, correct_index: null, correct_feedback: "", wrong_feedback: "" }),
      renderItem: (item, i, update, render, tools) => {
        if (!Array.isArray(item.options)) item.options = [];

        const options = item.options.map((option, k) => h("div", { class: "option-row" },
          item.is_quiz
            ? h("input", {
                type: "radio",
                name: `correct-${i}`,
                checked: item.correct_index === k,
                "aria-label": `Answer ${k + 1} is correct`,
                onChange: () => update({ correct_index: k }),
              })
            : h("span", { class: "option-spacer" }),
          textInput({ value: option, maxlength: "200", "aria-label": `Question ${i + 1} answer ${k + 1}` }, v => { item.options[k] = v; update({}); }),
          h("button", {
            type: "button",
            class: "btn btn-ghost btn-sm",
            "aria-label": `Remove answer ${k + 1}`,
            onClick: () => {
              item.options.splice(k, 1);
              if (item.correct_index === k) item.correct_index = null;
              else if (item.correct_index !== null && item.correct_index > k) item.correct_index -= 1;
              render();
            },
          }, "✕")
        ));

        return h("div", { class: "item" },
          textInput({ value: item.question, placeholder: "What do I love doing most with you?", maxlength: "500", "aria-label": `Question ${i + 1}` }, v => update({ question: v })),
          h("label", { class: "check-label" },
            h("input", {
              type: "checkbox",
              checked: item.is_quiz,
              onChange: e => { item.is_quiz = e.target.checked; if (!item.is_quiz) item.correct_index = null; render(); },
            }),
            "Has a right answer (quiz)"
          ),
          options,
          h("div", {}, h("button", {
            type: "button",
            class: "btn btn-outline btn-sm",
            onClick: () => { item.options.push(""); render(); },
          }, "+ Add answer")),
          h("div", { class: "feedback-grid" },
            textInput({ value: item.correct_feedback, placeholder: item.is_quiz ? "Message when right" : "Message after answering", maxlength: "300", "aria-label": `Question ${i + 1} feedback` }, v => update({ correct_feedback: v })),
            item.is_quiz && textInput({ value: item.wrong_feedback, placeholder: "Playful message when wrong", maxlength: "300", "aria-label": `Question ${i + 1} wrong feedback` }, v => update({ wrong_feedback: v }))
          ),
          tools
        );
      },
    },
  };

  document.querySelectorAll("[data-list]").forEach(container => listEditor(container, editors[container.dataset.list]));

  /* ------------------------------------------------------------------------
     Media upload
     ------------------------------------------------------------------------ */
  const ACCEPT = {
    PHOTO: ".jpg,.jpeg,.png,.webp",
    AUDIO: ".mp3,.wav,.m4a,.ogg",
    VIDEO: ".mp4,.webm,.mov",
  };
  const uploadForm = document.getElementById("mediaUploadForm");
  if (uploadForm) {
    const mediaType = uploadForm.querySelector("[name=media_type]");
    const fileInput = uploadForm.querySelector("[name=file]");
    const syncAccept = () => { if (mediaType && fileInput) fileInput.accept = ACCEPT[mediaType.value] || ""; };
    if (mediaType) mediaType.addEventListener("change", syncAccept);
    syncAccept();

    uploadForm.addEventListener("submit", async event => {
      event.preventDefault();
      const status = document.getElementById("mediaUploadStatus");
      const button = uploadForm.querySelector("button[type=submit]");
      status.textContent = "Uploading…";
      button.disabled = true;
      try {
        const response = await fetch(uploadForm.action, { method: "POST", body: new FormData(uploadForm) });
        const data = await response.json();
        if (response.ok) {
          window.location.reload();
          return;
        }
        status.textContent = typeof data.error === "string"
          ? data.error
          : Object.values(data.error || {}).flat().join(" ") || "Upload failed.";
      } catch (err) {
        status.textContent = "Upload failed. Please try again.";
      }
      button.disabled = false;
    });
  }
})();
