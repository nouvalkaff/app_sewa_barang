const storageKey = "mr-kost:resident-names:v1";
const lastKey = "mr-kost:last-resident:v1";
const normalize = name => name.trim().toLocaleLowerCase("id-ID");

function readNames() {
    try {
        const names = JSON.parse(localStorage.getItem(storageKey));
        return Array.isArray(names) ? names.filter(name => typeof name === "string") : [];
    } catch {
        return [];
    }
}

function readLast() {
    try {
        const last = JSON.parse(localStorage.getItem(lastKey));
        if (typeof last?.name === "string") return last;
    } catch {
        // Unreadable data is treated as a first visit.
    }
    return {name: readNames()[0] ?? ""};
}

export default function({parentElement, data, setStateValue, setTriggerValue}) {
    if (data?.save) {
        const previous = readNames().filter(name => normalize(name) !== normalize(data.save.name));
        try {
            localStorage.setItem(storageKey, JSON.stringify([data.save.name, ...previous]));
            localStorage.setItem(lastKey, JSON.stringify(data.save));
        } catch {
            // Private browsing or a full storage quota must not block checkout.
        }
        return;
    }

    if (!parentElement.querySelector("input")) {
        parentElement.innerHTML = `
            <label for="resident-name">Nama</label>
            <input id="resident-name" type="text" autocomplete="off"
                   placeholder="Masukkan nama kamu" role="combobox"
                   aria-autocomplete="list" aria-controls="resident-options" aria-expanded="false">
            <div id="resident-options" role="listbox" aria-label="Nama sebelumnya" hidden></div>
        `;
        const last = readLast();
        if (last.name) {
            parentElement.querySelector("input").value = last.name;
            setStateValue("value", last.name);
            setTriggerValue("last", last);
        }
    }
    const input = parentElement.querySelector("input");
    const list = parentElement.querySelector('[role="listbox"]');
    let active = -1;

    function close() {
        list.hidden = true;
        input.setAttribute("aria-expanded", "false");
        input.removeAttribute("aria-activedescendant");
        active = -1;
    }

    function select(option) {
        input.value = option.textContent;
        close();
        setStateValue("value", input.value);
    }

    function suggest() {
        close();
        list.replaceChildren();
        const query = normalize(input.value);
        if (!query) return;
        for (const name of readNames()) {
            if (!normalize(name).startsWith(query)) continue;
            const option = document.createElement("div");
            option.id = "resident-option-" + list.childElementCount;
            option.setAttribute("role", "option");
            option.textContent = name;
            option.onmousedown = event => event.preventDefault();
            option.onclick = () => select(option);
            list.append(option);
        }
        if (list.childElementCount) {
            list.hidden = false;
            list.scrollTop = 0;
            input.setAttribute("aria-expanded", "true");
        }
    }

    input.onfocus = suggest;
    input.oninput = suggest;
    input.onblur = () => {
        close();
        setStateValue("value", input.value);
    };
    input.onkeydown = event => {
        if (event.isComposing) return;
        if (event.key === "Enter") {
            event.preventDefault();
            if (active >= 0) select(list.children[active]);
            else input.blur();
        } else if (event.key === "Escape") {
            close();
        } else if (event.key === "ArrowDown" || event.key === "ArrowUp") {
            if (list.hidden) suggest();
            if (list.hidden) return;
            event.preventDefault();
            const last = list.childElementCount - 1;
            list.children[active]?.removeAttribute("aria-selected");
            if (event.key === "ArrowDown") active = active === last ? 0 : active + 1;
            else active = active <= 0 ? last : active - 1;
            const option = list.children[active];
            option.setAttribute("aria-selected", "true");
            input.setAttribute("aria-activedescendant", option.id);
            option.scrollIntoView({block: "nearest"});
        }
    };
}
