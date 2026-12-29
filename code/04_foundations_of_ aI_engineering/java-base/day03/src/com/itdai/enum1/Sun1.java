package com.itdai.enum1;

/**
 枚举类的定义方式：enum 类名
 枚举类场景：
     当某个类的对象的个数是有限个，只需要在类的第一行，给提供的对象起对应的变量名存储即可。
     变量名，默认使用public static final修饰， 常量的语法起名
 枚举项：给该类型提供的对象名

 */
public enum Sun1 {
    S1,S2;

    //public static final Sun1 S1 = new Sun1();
    //public static final Sun1 S2 = new Sun1();
    // private Sun1(){}

    private int age;
    private String name;

    public int getAge() {
        return age;
    }

    public void setAge(int age) {
        this.age = age;
    }

    public String getName() {
        return name;
    }

    public void setName(String name) {
        this.name = name;
    }


    public void show(){
        System.out.println("这是一个枚举类");
    }
}
