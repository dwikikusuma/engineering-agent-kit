function checkout(items, discount) {
    let total = 0;

    for (const item of items) {
        total += item.price * item.quantity;
    }

    return {
        total: total - discount,
        status: "success"
    };
}

module.exports = { checkout };
