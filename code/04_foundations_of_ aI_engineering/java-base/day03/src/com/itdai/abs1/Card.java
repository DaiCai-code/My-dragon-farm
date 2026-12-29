package com.itdai.abs1;

public abstract class Card {
    private String owner;
    private double balance;

    public abstract void pay(double money);

    public Card() {
    }

    public Card(String owner, double balance) {
        this.owner = owner;
        this.balance = balance;
    }

    public String getOwner() {
        return owner;
    }

    public void setOwner(String owner) {
        this.owner = owner;
    }

    public double getBalance() {
        return balance;
    }

    public void setBalance(double balance) {
        this.balance = balance;
    }
}
