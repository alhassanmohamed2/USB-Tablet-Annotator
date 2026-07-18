const canvas = document.getElementById('drawingCanvas');
const ctx = canvas.getContext('2d', { willReadFrequently: true });

const clearBtn = document.getElementById('clearBtn');
const eraserBtn = document.getElementById('eraserBtn');
const colorPicker = document.getElementById('colorPicker');
const sizePicker = document.getElementById('sizePicker');

let isDrawing = false;
let isEraser = false;
let currentColor = colorPicker.value;
let currentSize = sizePicker.value;
let ws;

function initWebSocket() {
    const protocol = window.location.protocol === 'https:' ? 'wss:' : 'ws:';
    const wsUrl = `${protocol}//${window.location.host}/ws`;
    ws = new WebSocket(wsUrl);

    ws.onopen = () => console.log("WebSocket connected");
    ws.onclose = () => {
        console.log("WebSocket disconnected. Reconnecting in 2s...");
        setTimeout(initWebSocket, 2000);
    };
    ws.onerror = (e) => console.error("WebSocket error:", e);
}

function resizeCanvas() {
    canvas.width = window.innerWidth;
    canvas.height = window.innerHeight;
}

window.addEventListener('resize', resizeCanvas);
resizeCanvas();

function sendDrawEvent(x, y, isNewStroke) {
    if (!ws || ws.readyState !== WebSocket.OPEN) return;
    
    // Normalize coordinates so they work on any screen size on the receiving end
    const nx = x / canvas.width;
    const ny = y / canvas.height;
    
    // Normalize the size proportionally to canvas width to maintain relative thickness
    const nsize = currentSize / canvas.width;
    
    const payload = {
        type: 'draw',
        x: nx,
        y: ny,
        color: isEraser ? 'erase' : currentColor,
        size: nsize,
        isNewStroke: isNewStroke
    };
    ws.send(JSON.stringify(payload));
}

function sendClearEvent() {
    if (!ws || ws.readyState !== WebSocket.OPEN) return;
    ws.send(JSON.stringify({ type: 'clear' }));
}

// Draw locally for feedback
function drawLocally(x, y, isNewStroke) {
    if (isNewStroke) {
        ctx.beginPath();
        ctx.moveTo(x, y);
    } else {
        ctx.lineTo(x, y);
        ctx.strokeStyle = isEraser ? '#1a1a1a' : currentColor;
        ctx.lineWidth = isEraser ? currentSize * 3 : currentSize;
        ctx.lineCap = 'round';
        ctx.lineJoin = 'round';
        ctx.stroke();
    }
}

// Pointer events handle both mouse, touch, and pen (like Huawei Pencil)
canvas.addEventListener('pointerdown', (e) => {
    // Only allow pen or mouse. Block finger touch.
    if (e.pointerType === 'touch') return;
    
    isDrawing = true;
    drawLocally(e.clientX, e.clientY, true);
    sendDrawEvent(e.clientX, e.clientY, true);
});

canvas.addEventListener('pointermove', (e) => {
    if (!isDrawing) return;
    if (e.pointerType === 'touch') return;
    
    drawLocally(e.clientX, e.clientY, false);
    sendDrawEvent(e.clientX, e.clientY, false);
});

canvas.addEventListener('pointerup', () => {
    isDrawing = false;
});

canvas.addEventListener('pointercancel', () => {
    isDrawing = false;
});

// UI Event Listeners
clearBtn.addEventListener('click', () => {
    ctx.clearRect(0, 0, canvas.width, canvas.height);
    sendClearEvent();
});

eraserBtn.addEventListener('click', () => {
    isEraser = !isEraser;
    eraserBtn.classList.toggle('active');
    // If we activate eraser, reset color picker visually but keep color var
    if (isEraser) {
        canvas.style.cursor = 'cell';
    } else {
        canvas.style.cursor = 'crosshair';
    }
});

colorPicker.addEventListener('input', (e) => {
    currentColor = e.target.value;
    if (isEraser) {
        isEraser = false;
        eraserBtn.classList.remove('active');
        canvas.style.cursor = 'crosshair';
    }
});

sizePicker.addEventListener('input', (e) => {
    currentSize = e.target.value;
});

// Start WebSocket
initWebSocket();
