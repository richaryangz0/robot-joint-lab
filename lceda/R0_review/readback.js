// 在嘉立创专业版当前原理图调用。返回值仅含位号、脚号和网络，不含工程账户信息。
const comps=Object.values(JSON.parse(await eda.sch_Netlist.getNetlist("JLCEDA")).components);
return Object.fromEntries(comps.map(c=>[c.props.Designator,Object.fromEntries(Object.values(c.pinInfoMap).map(p=>[p.number,p.net]))]));
