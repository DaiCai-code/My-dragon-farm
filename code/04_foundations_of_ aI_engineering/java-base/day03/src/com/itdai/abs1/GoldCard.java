package com.itdai.abs1;

public class GoldCard extends Card {
    public GoldCard() {
    }

    public GoldCard(String owner, double balance) {
        super(owner, balance);
    }

    @Override
    public void pay(double money) {
        double paid = money*0.8;
        if (paid <= getBalance()){
            setBalance(getBalance() - paid);
            System.out.println(getOwner() + " Paid " + paid + " using Gold Card "+" have: "+getBalance()+" left ");
        }else{
            System.out.println("Not enough balance");
        }
    }
}
