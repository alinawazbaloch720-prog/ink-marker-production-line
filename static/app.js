async function updateDashboard() {

    const response = await fetch('/api/state');
    const data = await response.json();

    document.getElementById('good').innerText = data.good;
    document.getElementById('reject').innerText = data.reject;
    document.getElementById('temperature').innerText = data.temperature + ' °C';
    document.getElementById('machine_state').innerText = data.state;

    document.getElementById('defect_reason').innerText =
    data.defect_reason;

    const alarm = document.getElementById('alarm');

    if (data.alarm) {
        alarm.innerText = 'HIGH REJECT RATE';
        alarm.className = 'alarm-red';
    }
    else {
        alarm.innerText = 'NORMAL';
        alarm.className = 'alarm-green';
    }
}

async function startLine() {
    await fetch('/start', {
        method: 'POST'
    });
}

async function stopLine() {
    await fetch('/stop', {
        method: 'POST'
    });
}

async function resetLine() {
    await fetch('/reset', {
        method: 'POST'
    });
}

setInterval(updateDashboard, 1000);