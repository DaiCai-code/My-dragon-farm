package com.itdai.oop.demo1;

public class OOPDemo {
    public static void main(String[] args) {
        Phone phone1 = new Phone();
        Phone phone2 = new Phone();

        phone1.brand = "锤子T1";
        phone1.price = 3000;
        phone1.color = "黑色";

        phone2.brand = "华为Mate30";
        phone2.price = 5000;
        phone2.color = "白色";

        phone1.call("12345678901");
        phone2.call("01234567890");

        phone1.intro();
        phone2.intro();
    }
}
