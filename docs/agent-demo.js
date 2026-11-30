const demo = document.querySelector('#agent-demo');
const trace = demo.querySelector('ol');
const advance = demo.querySelector('[data-advance]');
const reset = demo.querySelector('[data-reset]');
const states = {
    retry: [
        '第 1 輪｜查教材索引。觀察：索引列出標題，沒有提供可引用的定義。',
        '第 2 輪｜改查 Wiki 中的官方工具教材 S04。觀察：找到工具由外部程式執行的說明。',
        '結束｜已找到可追溯的依據。答案：模型提出工具呼叫，外部程式執行並回傳結果。'
    ],
    stop: [
        '第 1 輪｜查教材索引。觀察：沒有可引用的定義。',
        '第 2 輪｜改查官方教材。觀察：本案例模擬教材無法讀取。',
        '結束｜已達兩輪上限。記錄缺少依據，將這個主張標為待補。'
    ]
};
let step = 0;
const route = demo.querySelector('select');

function restart() {
    trace.replaceChildren();
    step = 0;
    advance.disabled = false;
    advance.textContent = '執行下一步';
}

advance.addEventListener('click', () => {
    const entries = states[route.value];
    const entry = document.createElement('li');
    entry.textContent = entries[step++];
    trace.append(entry);
    if (step === entries.length) {
        advance.disabled = true;
        reset.focus();
    }
});
route.addEventListener('change', restart);
reset.addEventListener('click', () => {
    restart();
    advance.focus();
});
