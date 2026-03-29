function collectProfile(prefix) {
    const val = (id) => {
        const el = document.getElementById(`${prefix}-${id}`);
        return el ? el.value.trim() : '';
    };
    const commaSplit = (id) => {
        const v = val(id);
        return v ? v.split(',').map(s => s.trim()).filter(Boolean) : null;
    };

    return {
        name: val('name'),
        date_of_birth: val('dob'),
        city_of_birth: val('birth-city'),
        city_grew_up: val('grew-up-city') || null,
        schools: commaSplit('schools'),
        family_member_count: val('family-size') ? parseInt(val('family-size')) : null,
        close_to: val('close-to') || null,
        extrovert_introvert: val('social') || null,
        mbti: val('mbti') || null,
        universities: commaSplit('universities'),
        highest_education: val('education') || null,
        personality_description: val('personality-desc') || null,
        hobbies: commaSplit('hobbies'),
        love_language: val('love-language') || null,
        attachment_style: val('attachment') || null,
        values: commaSplit('values'),
        deal_breakers: commaSplit('deal-breakers'),
        religion: val('religion') || null,
        languages_spoken: commaSplit('languages'),
        career_field: val('career') || null,
        income: val('income') || null
    };
}

function validateForm() {
    const required = [
        ['boy-name', 'His Name'],
        ['boy-dob', 'His Date of Birth'],
        ['boy-birth-city', 'His City of Birth'],
        ['girl-name', 'Her Name'],
        ['girl-dob', 'Her Date of Birth'],
        ['girl-birth-city', 'Her City of Birth']
    ];
    const missing = [];
    for (const [id, label] of required) {
        const el = document.getElementById(id);
        if (!el || !el.value.trim()) {
            missing.push(label);
            if (el) el.classList.add('error');
        } else {
            if (el) el.classList.remove('error');
        }
    }
    if (missing.length > 0) {
        alert('Please fill in: ' + missing.join(', '));
        return false;
    }
    return true;
}

document.addEventListener('DOMContentLoaded', () => {
    document.getElementById('analyze-btn').addEventListener('click', (e) => {
        e.preventDefault();
        if (!validateForm()) return;
        const boy = collectProfile('boy');
        const girl = collectProfile('girl');
        showView('progress-view');
        startAnalysis(boy, girl);
    });
});
