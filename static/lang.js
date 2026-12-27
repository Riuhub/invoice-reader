const texts = {
    el: {
        app_name: "Ανάγνωση Τιμολογίων",
        number: "Αριθμός",
        date: "Ημερομηνία",
        issuer: "Εκδότης",
        customer: "Πελάτης",
        net: "Καθαρή αξία",
        vat: "ΦΠΑ",
        total: "Σύνολο",
        problems: "Προβλήματα",
        invoice: "Παραστατικό",
        view: "Προβολή",
        edit: "Επεξεργασία",
        delete: "Διαγραφή",
        delete_question: "Διαγραφή του τιμολογίου;",
        approved: "Εγκρίθηκε",
        download_excel: "Λήψη Excel",
        search_invoices: "Αναζήτηση αριθμού, εκδότη, πελάτη...",
        from: "Από",
        to: "Έως",
        clear: "Καθαρισμός",
        no_invoices: "Δεν υπάρχουν αποθηκευμένα τιμολόγια.",
        none_found: "Δεν βρέθηκαν τιμολόγια.",
        upload_title: "Ανέβασμα τιμολογίων",
        read_button: "Ανάγνωση",
        clear_list: "Καθαρισμός λίστας",
        fake_only: "Χρησιμοποιήστε μόνο εικονικά τιμολόγια.",
        choose_file: "Επιλέξτε πρώτα τουλάχιστον ένα αρχείο.",
        ready_ok: "Έτοιμο, χωρίς προβλήματα",
        ready: "Έτοιμο",
        to_check: "πρόβλημα(τα) προς έλεγχο",
        saved_state: "Αποθηκεύτηκε",
        try_again: "Δοκιμή ξανά",
        saved_as: "Αποθηκεύτηκε ως τιμολόγιο #",
        could_not_save: "Η αποθήκευση απέτυχε.",
        changes_saved: "Οι αλλαγές αποθηκεύτηκαν.",
        editing: "Επεξεργασία τιμολογίου #",
        reviewing: "Έλεγχος αρχείου από τα εισερχόμενα",
        edit_invoice: "Επεξεργασία τιμολογίου",
        review_invoice: "Έλεγχος τιμολογίου",
        dismissed_invoice: "Απορριφθέν τιμολόγιο",
        no_problems: "Δεν βρέθηκαν προβλήματα.",
        please_check: "Ελέγξτε:",
        document_type: "Τύπος παραστατικού",
        series_number: "Σειρά / αριθμός",
        issue_date: "Ημερομηνία",
        issuer_name: "Επωνυμία εκδότη",
        issuer_afm: "ΑΦΜ εκδότη",
        customer_name: "Επωνυμία πελάτη",
        customer_afm: "ΑΦΜ πελάτη",
        net_total: "Καθαρή αξία",
        vat_total: "Σύνολο ΦΠΑ",
        grand_total: "Γενικό σύνολο",
        description: "Περιγραφή",
        qty: "Ποσότητα",
        unit_price: "Τιμή μονάδας",
        vat_rate: "ΦΠΑ %",
        restore_inbox: "Επαναφορά στα εισερχόμενα",
        save_changes: "Αποθήκευση αλλαγών",
        approve: "Έγκριση και αποθήκευση",
        inbox: "Εισερχόμενα",
        saved: "Αποθηκευμένα",
        upload: "Ανέβασμα",
        dismissed: "Απορριφθέντα",
        file: "Αρχείο",
        status: "Κατάσταση",
        waiting: "Σε αναμονή",
        reading: "Διαβάζεται...",
        to_review: "Προς έλεγχο",
        failed: "Απέτυχε",
        review: "Έλεγχος",
        dismiss: "Απόρριψη",
        retry: "Δοκιμή ξανά",
        restore: "Επαναφορά",
        inbox_empty: "Δεν υπάρχουν εισερχόμενα αρχεία.",
        no_dismissed: "Δεν βρέθηκαν απορριφθέντα αρχεία.",
        search_file: "Αναζήτηση αρχείου...",
        dismiss_question: "Απόρριψη του αρχείου;",
        settings: "Ρυθμίσεις",
        insert_key: "Εισάγετε το κλειδί Gemini",
        save: "Αποθήκευση",
        key_saved: "Το κλειδί αποθηκεύτηκε ✓",
        no_key: "Δεν υπάρχει ακόμα κλειδί.",
        "Please paste your key.": "Επικολλήστε το κλειδί σας.",
        "Add your Gemini key in Settings.": "Προσθέστε το κλειδί Gemini στις Ρυθμίσεις.",
        "The Gemini key is not valid. Check it in Settings.": "Το κλειδί Gemini δεν είναι έγκυρο. Ελέγξτε το στις Ρυθμίσεις.",

        // messages that come from the server (the English text is the key)
        "The AI service is busy or the file could not be read.": "Η υπηρεσία AI είναι απασχολημένη ή το αρχείο δεν διαβάζεται.",
        "File not found.": "Το αρχείο δεν βρέθηκε.",
        "This file cannot be dismissed now.": "Το αρχείο δεν μπορεί να απορριφθεί τώρα.",
        "This file is not dismissed.": "Το αρχείο δεν είναι απορριφθέν.",
        "The file is missing from the dismissed folder.": "Το αρχείο λείπει από τον φάκελο dismissed.",
        "Only failed files can be retried.": "Μόνο τα αρχεία που απέτυχαν δοκιμάζονται ξανά.",
        "The file is no longer in the inbox folder.": "Το αρχείο δεν είναι πια στον φάκελο inbox.",
        "Interrupted. Choose the file again.": "Διακόπηκε. Επιλέξτε ξανά το αρχείο.",
        "Could not reach the server.": "Δεν υπάρχει σύνδεση με τον διακομιστή.",
        "The AI service is busy. Please try again.": "Η υπηρεσία AI είναι απασχολημένη. Δοκιμάστε ξανά.",
        "Please upload a PDF, PNG, JPG or JPEG file": "Ανεβάστε αρχείο PDF, PNG, JPG ή JPEG.",
        "Invoice not found": "Το τιμολόγιο δεν βρέθηκε.",
        "This inbox file is not ready for review": "Το αρχείο δεν είναι ακόμα έτοιμο για έλεγχο."
    },
    en: {
        app_name: "Invoice Reader",
        number: "Number",
        date: "Date",
        issuer: "Issuer",
        customer: "Customer",
        net: "Net",
        vat: "VAT",
        total: "Total",
        problems: "Problems",
        invoice: "Invoice",
        view: "View",
        edit: "Edit",
        delete: "Delete",
        delete_question: "Delete this invoice?",
        approved: "approved",
        download_excel: "Download Excel",
        search_invoices: "Search number, issuer, customer...",
        from: "From",
        to: "To",
        clear: "Clear",
        no_invoices: "No invoices saved yet.",
        none_found: "No invoices found.",
        upload_title: "Upload invoices",
        read_button: "Read invoices",
        clear_list: "Clear list",
        fake_only: "Use only fake invoices.",
        choose_file: "Choose at least one file first.",
        ready_ok: "Ready, no problems",
        ready: "Ready",
        to_check: "problem(s) to check",
        saved_state: "Saved",
        try_again: "Try again",
        saved_as: "Saved as invoice #",
        could_not_save: "Could not save.",
        changes_saved: "Changes saved.",
        editing: "Editing invoice #",
        reviewing: "Reviewing inbox file",
        edit_invoice: "Edit invoice",
        review_invoice: "Review invoice",
        dismissed_invoice: "Dismissed invoice",
        no_problems: "No problems found.",
        please_check: "Please check:",
        document_type: "Document type",
        series_number: "Series / number",
        issue_date: "Date",
        issuer_name: "Issuer name",
        issuer_afm: "Issuer ΑΦΜ",
        customer_name: "Customer name",
        customer_afm: "Customer ΑΦΜ",
        net_total: "Net total",
        vat_total: "VAT total",
        grand_total: "Grand total",
        description: "Description",
        qty: "Qty",
        unit_price: "Unit price",
        vat_rate: "VAT %",
        restore_inbox: "Restore to inbox",
        save_changes: "Save changes",
        approve: "Approve and save",
        inbox: "Inbox",
        saved: "Saved invoices",
        upload: "Upload",
        dismissed: "Dismissed",
        file: "File",
        status: "Status",
        waiting: "Waiting",
        reading: "Reading...",
        to_review: "To review",
        failed: "Failed",
        review: "Review",
        dismiss: "Dismiss",
        retry: "Retry",
        restore: "Restore",
        inbox_empty: "The inbox is empty.",
        no_dismissed: "No dismissed files found.",
        search_file: "Search file name...",
        dismiss_question: "Dismiss this file?",
        settings: "Settings",
        insert_key: "Insert your Gemini key",
        save: "Save",
        key_saved: "Key saved ✓",
        no_key: "No key yet."
    }
};

const lang = localStorage.getItem("lang") === "en" ? "en" : "el";  // Greek is the default

// returns the text in the chosen language, or the key itself if there is none
function t(key) {
    return texts[lang][key] || key;
}

// the warnings come from Python in English, so they are translated here
const problemsInGreek = [
    [/^This invoice is already saved as invoice #(.*)$/, "Αυτό το τιμολόγιο υπάρχει ήδη ως τιμολόγιο #$1"],
    [/^Issuer ΑΦΜ is not valid: (.*)$/, "Μη έγκυρο ΑΦΜ εκδότη: $1"],
    [/^Customer ΑΦΜ is not valid: (.*)$/, "Μη έγκυρο ΑΦΜ πελάτη: $1"],
    [/^Date is not valid: (.*)$/, "Μη έγκυρη ημερομηνία: $1"],
    [/^Line does not add up: (.*)$/, "Η γραμμή δεν βγαίνει σωστά: $1"],
    [/^Lines add up to (.*) but net total is (.*)$/, "Οι γραμμές αθροίζουν $1 αλλά η καθαρή αξία είναι $2"],
    [/^VAT should be (.*) but it says (.*)$/, "Ο ΦΠΑ έπρεπε να είναι $1 αλλά γράφει $2"],
    [/^Net \+ VAT is (.*) but total says (.*)$/, "Καθαρή αξία + ΦΠΑ = $1 αλλά το σύνολο γράφει $2"]
];

function translateProblem(problem) {
    if (lang === "en") {
        return problem;
    }
    for (const [english, greek] of problemsInGreek) {
        if (english.test(problem)) {
            return problem.replace(english, greek);
        }
    }
    return problem;
}

function toggleLang() {
    localStorage.setItem("lang", lang === "el" ? "en" : "el");
    location.reload();
}

function translatePage() {
    document.documentElement.lang = lang;
    for (const element of document.querySelectorAll("[data-t]")) {
        element.textContent = t(element.dataset.t);
    }
    for (const element of document.querySelectorAll("[data-placeholder]")) {
        element.placeholder = t(element.dataset.placeholder);
    }
    document.getElementById("langButton").textContent = lang === "el" ? "EN" : "ΕΛ";
}

translatePage();