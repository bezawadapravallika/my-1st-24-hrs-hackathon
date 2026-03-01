async function addExpense() {
    const amount = document.getElementById("amount").value;
    const category = document.getElementById("category").value;

    await fetch("/add_expense", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ amount: amount, category: category })
    });

    loadExpenses();
}

async function loadExpenses() {
    const response = await fetch("/get_expenses");
    const data = await response.json();

    let total = 0;
    const list = document.getElementById("expenseList");
    list.innerHTML = "";

    data.forEach(exp => {
        total += parseFloat(exp.amount);
        const li = document.createElement("li");
        li.textContent = exp.category + " - ₹" + exp.amount;
        list.appendChild(li);
    });

    document.getElementById("total").textContent = total;
}

loadExpenses();

// Your new greet function
function greet() {
    alert('Hello Chinnu!');
}