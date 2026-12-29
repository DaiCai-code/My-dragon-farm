package com.itdai.abstract2;


/*父类要定义每一个子类共有内容
定义抽象类的场景:
    1. 如果该类的每一个子类都需要强制拥有某个功能,但是每个子类的该功能有不同的实现逻辑
       可以将该功能定义为抽象,将该类定义为抽象
    2. 将来父类中定义过该抽象方法, 可以使用多态的语法, 提升代码的扩展性
*/
public abstract class Card {
    private String ownerName;
    private double balance;

    public Card() {
    }
    public Card(String ownerName, double balance) {
        this.ownerName = ownerName;
        this.balance = balance;
    }
    public String getOwnerName() {
        return ownerName;
    }
    public void setOwnerName(String ownerName) {
        this.ownerName = ownerName;
    }
    public double getBalance() {
        return balance;
    }
    public void setBalance(double balance) {
        this.balance = balance;
    }

    //因为每个子类的pay方法实现逻辑不同,所以定义为抽象方法
    //想要让每一个子类强制拥有该功能,并重写该功能,所以定义为抽象的
    public abstract void pay(double money);
}
