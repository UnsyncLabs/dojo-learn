// SPDX-License-Identifier: MIT
// Copyright (C) 2026 Joshua Garcia Nieves (Y0shm4st3r)
// Escrito con Codex (gpt-6.2-sol)
//
// Source of rust-card-allocation.wasm. From this directory:
// rustc --edition 2021 --target wasm32-wasip1 -C opt-level=1 -C debuginfo=0 -C link-arg=--max-memory=67108864 -C strip=symbols rust-card-allocation.rs -o rust-card-allocation.wasm

fn main() {
    let mut line = String::new();
    std::io::stdin().read_line(&mut line).unwrap();
    let cards: i32 = line.trim().parse().unwrap();
    line.clear();
    std::io::stdin().read_line(&mut line).unwrap();
    let capacity: i32 = line.trim().parse().unwrap();
    line.clear();
    std::io::stdin().read_line(&mut line).unwrap();
    let reserve: i32 = line.trim().parse().unwrap();
    let cards = cards - reserve;
    println!("{}|{}", cards / capacity, cards % capacity);
}
