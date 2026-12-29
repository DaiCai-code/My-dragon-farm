package com.itdai.abs1;

public class SilverGod extends Card {
    public SilverGod() {
    }

    public SilverGod(String owner, double balance) {
        super(owner, balance);
    }

    @Override
    public void pay(double money) {
        double paid = money*0.85;
        if (paid <= getBalance()){
            setBalance(getBalance() - paid);
            System.out.println(getOwner() + " Paid " + paid + " using Silver Card "+" have: "+getBalance()+" left ");
        }else{
            System.out.println("Not enough balance");
        }
    }
}
