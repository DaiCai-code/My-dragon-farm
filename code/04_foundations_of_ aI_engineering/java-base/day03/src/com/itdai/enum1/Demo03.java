package com.itdai.enum1;

public class Demo03 {

    public static void main(String[] args) {

        Person p1 = new Person("张三",Gender.MAN,23);
        Person p2 = new Person("李四",Gender.WOMAN,24);

        Person p3 = new Person("王五",Gender.MAN,25);
        Person p4 = new Person("赵六",Gender.WOMAN,26);

        Person p5 = new Person("周七",Gender.MAN_AND_WOMAN,25);

        System.out.println(p1);
        System.out.println(p2);

    }
}
