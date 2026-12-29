package com.itdai.homework.work1;

public class Test {
    public static void main(String[] args) {
        Person person = new Person();
        person.setName("张三");
        person.setAge(18);
        person.setSex("男");
        System.out.println(person.getName() + " " + person.getAge() + " " + person.getSex());
    }
}
