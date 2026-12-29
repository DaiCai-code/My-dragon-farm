package com.itdai.enum1;

public class Demo02 {
    public static void main(String[] args) {

//        Sun1 s1 = new Sun1();
        Sun1 s1 = Sun1.S1;
        s1.show();
        s1.setName("太阳公公");
        s1.setAge(10000000);
        System.out.println(s1.getName() + "..." + s1.getAge());
    }
}
