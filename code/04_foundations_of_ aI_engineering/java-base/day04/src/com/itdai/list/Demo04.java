package com.itdai.list;

import java.util.ArrayList;
import java.util.Iterator;

public class Demo04 {
    public static void main(String[] args) {

        ArrayList<Person> list = new ArrayList<>();
        list.add(new Person("张三",23));
        list.add(new Person("李四",24));
        list.add(new Person("王五",25));
        list.add(new Person("赵六",26));

        //获取每个人的姓名,打印
        for(int i = 0; i <= list.size()-1;i++){
            Person per = list.get(i);
            System.out.println(per.getName());
        }

        for (Person person : list) {
            System.out.println(person.getName());
        }

        Iterator<Person> it = list.iterator();
        while(it.hasNext()){
            Person person = it.next();
            System.out.println(person.getName());
        }

        list.forEach(per -> System.out.println(per.getName()));
    }
}
