package com.itdai.map;

import java.util.Collection;
import java.util.HashMap;
import java.util.Set;

public class Demo02 {
    public static void main(String[] args) {

        HashMap<String,Double> hm = new HashMap<>();
        hm.put("张三",99.8); //添加键值对,如果key不存在,添加;  如果key存在,为修改
        hm.put("李四",89.8);
        hm.put("王五",69.8);
        hm.put("赵六",79.8);

        System.out.println(hm.size());  //获取map集合中元素的对数
        System.out.println(hm.isEmpty()); //判断集合是否为空,为空true,否则为false
        hm.clear();//清空集合
        System.out.println(hm.isEmpty());

        System.out.println(hm.get("张三"));//根据key获取对应的 value
        hm.remove("张三");//根据key删除该对数据
        System.out.println(hm);

        System.out.println(hm.containsKey("张三"));//判断集合是否包含某个key
        System.out.println(hm.containsKey("李四"));
        System.out.println(hm.containsValue("王五"));//判断集合是否包含某个value
        System.out.println(hm.containsValue(79.8));

        Set<String> set = hm.keySet();//收集集合中所有的key到一个单列集合中
        System.out.println(set);

        Collection<Double> values = hm.values();  //收集每个元素的value到一个单列集合中
        System.out.println(values);

    }
}
