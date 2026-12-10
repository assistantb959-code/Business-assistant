(function(){
  // 1. Get the business slug from the script tag (e.g., ?business=zuri)
  const scriptTag = document.currentScript;
  const urlParams = new URL(scriptTag.src).searchParams;
  const businessSlug = urlParams.get('business') || 'demo';
  
  // Note: When Railway is live, change this to your Railway URL!
  const API_URL = "http://localhost:8000"; 

  // 2. Create the CSS styles for the bubble and chat window
  const style = document.createElement('style');
  style.innerHTML = `
    .tbag-bubble-btn { position: fixed; bottom: 20px; right: 20px; width: 60px; height: 60px; border-radius: 50%; background-color: #7c3aed; color: white; border: none; cursor: pointer; box-shadow: 0 4px 12px rgba(0,0,0,0.15); font-size: 30px; display: flex; align-items: center; justify-content: center; z-index: 999999; transition: transform 0.2s; }
    .tbag-bubble-btn:hover { transform: scale(1.05); }
    .tbag-chat-window { position: fixed; bottom: 90px; right: 20px; width: 350px; height: 500px; background: white; border-radius: 12px; box-shadow: 0 8px 24px rgba(0,0,0,0.2); display: none; flex-direction: column; overflow: hidden; z-index: 999999; font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, Helvetica, Arial, sans-serif; }
    .tbag-chat-window.open { display: flex; }
    .tbag-header { background: #7c3aed; color: white; padding: 15px; font-weight: bold; font-size: 16px; display: flex; justify-content: space-between; align-items: center; }
    .tbag-close { cursor: pointer; font-size: 20px; }
    .tbag-messages { flex: 1; padding: 15px; overflow-y: auto; background: #f9fafb; }
    .tbag-msg-ai { background: #ede9fe; color: #1f2937; padding: 10px 14px; border-radius: 12px 12px 12px 0; margin-bottom: 10px; max-width: 85%; font-size: 14px; }
    .tbag-product-card { display: flex; align-items: center; background: white; border: 1px solid #e5e7eb; border-radius: 8px; padding: 8px; margin-bottom: 8px; box-shadow: 0 1px 3px rgba(0,0,0,0.05); }
    .tbag-product-card img { width: 50px; height: 50px; border-radius: 6px; object-fit: cover; margin-right: 10px; }
    .tbag-product-info { flex: 1; }
    .tbag-product-name { font-weight: 600; font-size: 13px; color: #111827; }
    .tbag-product-price { color: #7c3aed; font-size: 12px; font-weight: bold; }
    .tbag-view-btn { background: #7c3aed; color: white; text-decoration: none; padding: 6px 12px; border-radius: 6px; font-size: 12px; font-weight: 600; }
    .tbag-input-area { display: flex; border-top: 1px solid #e5e7eb; padding: 10px; background: white; }
    .tbag-input { flex: 1; border: none; outline: none; padding: 8px; font-size: 14px; }
    .tbag-send-btn { background: #7c3aed; color: white; border: none; border-radius: 6px; padding: 8px 16px; cursor: pointer; font-weight: bold; }
  `;
  document.head.appendChild(style);

  // 3. Create HTML Elements
  const btn = document.createElement('button');
  btn.className = 'tbag-bubble-btn';
  btn.innerHTML = '💬';
  
  const chatWindow = document.createElement('div');
  chatWindow.className = 'tbag-chat-window';
  chatWindow.innerHTML = `
    <div class="tbag-header">
      <span>Zuri Assistant</span>
      <span class="tbag-close">×</span>
    </div>
    <div class="tbag-messages" id="tbag-msg-container"></div>
    <div class="tbag-input-area">
      <input type="text" class="tbag-input" placeholder="Type a message..." id="tbag-input">
      <button class="tbag-send-btn">Send</button>
    </div>
  `;

  document.body.appendChild(btn);
  document.body.appendChild(chatWindow);

  // 4. Logic for opening/closing
  btn.onclick = () => chatWindow.classList.add('open');
  chatWindow.querySelector('.tbag-close').onclick = () => chatWindow.classList.remove('open');

  // 5. Simulate the AI's First Message and Product Cards
  function showFirstMessage() {
    const container = document.getElementById('tbag-msg-container');
    
    // Exact message requested by CEO
    const aiMsg = document.createElement('div');
    aiMsg.className = 'tbag-msg-ai';
    aiMsg.innerText = "Hi! Can I help you to find products?";
    container.appendChild(aiMsg);

    // Small Image + Price Cards (Using the Zuri seed data)
    const products = [
      { name: "Red Dress", price: "20,000 RWF", img: "https://images.unsplash.com/photo-1595777457583-95e059d581b8?w=100&h=100&fit=crop" },
      { name: "Black Shoes", price: "25,000 RWF", img: "https://images.unsplash.com/photo-1543163521-1bf539c55dd2?w=100&h=100&fit=crop" }
    ];

    products.forEach(prod => {
      const card = document.createElement('div');
      card.className = 'tbag-product-card';
      card.innerHTML = `
        <img src="${prod.img}" alt="${prod.name}">
        <div class="tbag-product-info">
          <div class="tbag-product-name">${prod.name}</div>
          <div class="tbag-product-price">${prod.price}</div>
        </div>
        <a href="#" class="tbag-view-btn">View</a>
      `;
      container.appendChild(card);
    });
  }

  // Show message when opened for the first time
  let hasOpened = false;
  btn.addEventListener('click', () => {
    if(!hasOpened) {
      showFirstMessage();
      hasOpened = true;
    }
  });

})();
