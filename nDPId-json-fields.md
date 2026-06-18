# nDPId JSON Event Field Reference

> 基于 nDPId 1.7 + 自定义 nDPI 5.1.0（含 AI 协议探测器）
> 从 `192.168.1.111:/opt/nDPId/build-custom-ndpi/nDPId` 实时抓取验证

## Wire Format

```
[5位长度][JSON message]\n
```

示例：
```
00623{"flow_event_id":7,"flow_event_name":"detected","thread_id":3,...}\n
```

---

## 1. Flow Events

Flow events 是 nDPId 输出的核心事件，表示一个网络流的生命周期。共 9 种：

| ID | Name | nDPI 子对象 | 说明 |
|----|------|------------|------|
| 1 | `new` | ❌ | 新流建立 |
| 2 | `end` | ❌ | TCP 流关闭 |
| 3 | `idle` | ❌ | 流超时 |
| 4 | `update` | ❌ | 长活流更新 |
| 5 | `analyse` | ❌ | 特征分析（需 `-A`） |
| 6 | `guessed` | ✅ | IP/端口猜测检测 |
| 7 | `detected` | ✅ | 成功 L7 协议检测 |
| 8 | `detection-update` | ✅ | 检测到更多协议信息 |
| 9 | `not-detected` | ✅ | 无法检测任何协议 |

### 1.1 通用字段（所有 Flow Events 共有）

```
字段                      类型       说明
────────────────────────────────────────────────────────────
alias                     str       实例别名
source                    str       网卡名 (e.g. ens64)
thread_id                 int       处理线程 ID
packet_id                 int       全局包序号
flow_id                   int       流 ID
flow_event_id             int       事件类型 ID (1-9)
flow_event_name           str       事件名称
flow_state                str       info / finished
flow_first_seen           int       首次出现时间 (usec)
flow_src_last_pkt_time    int       源端最后包时间 (usec)
flow_dst_last_pkt_time    int       目的端最后包时间 (usec)
flow_idle_time            int       空闲超时 (usec)
flow_src_packets_processed int      已处理源端包数
flow_dst_packets_processed int      已处理目的端包数
flow_src_min_l4_payload_len int     源端最小 L4 载荷
flow_src_max_l4_payload_len int     源端最大 L4 载荷
flow_src_tot_l4_payload_len int     源端总 L4 载荷字节
flow_dst_min_l4_payload_len int     目的端最小 L4 载荷
flow_dst_max_l4_payload_len int     目的端最大 L4 载荷
flow_dst_tot_l4_payload_len int     目的端总 L4 载荷字节
l3_proto                  str       ip4 / ip6 / unknown
l4_proto                  str/int   tcp / udp / icmp / icmp6 或协议号
midstream                 int       是否中间流 (0/1)
src_ip                    str       源 IP
dst_ip                    str       目的 IP
src_port                  int       源端口
dst_port                  int       目的端口
thread_ts_usec            int       线程时间戳 (usec)
vlan_id                   int       VLAN ID（可选）
```

### 1.2 `ndpi` 子对象（仅 detected/guessed/not-detected/detection-update）

#### 基础字段（全部协议）

```
ndpi.proto                 str       检测到的协议名
ndpi.proto_id              str       协议 ID 字符串
ndpi.proto_by_ip           str       IP 反查协议名
ndpi.proto_by_ip_id        int       IP 反查协议 ID（可选）
ndpi.category              str       分类名
ndpi.category_id           int       分类 ID
ndpi.breed                 str       安全评级: Safe/Acceptable/Fun/Unsafe/
                                     Potentially_Dangerous/Dangerous/Unrated
ndpi.encrypted             int       是否加密 (0/1)
ndpi.confidence            dict      置信度, 如 {"6":"DPI"}
ndpi.hostname              str       TLS SNI / HTTP Host（可选）
ndpi.domainame             str       提取的域名（可选）
ndpi.flow_risk             dict      风险信息（可选）
```

#### `ndpi.flow_risk` 子对象

```
ndpi.flow_risk.<id>.risk          str   风险名称 (e.g. "TLS Certificate Mismatch")
ndpi.flow_risk.<id>.severity      str   严重等级: Low/Medium/High/Severe
ndpi.flow_risk.<id>.risk_score    dict  风险评分
ndpi.flow_risk.<id>.risk_score.total   int   总评分
ndpi.flow_risk.<id>.risk_score.client  int   客户端评分
ndpi.flow_risk.<id>.risk_score.server  int   服务端评分
```

### 1.3 协议专属子对象

#### `ndpi.tls` — TLS/HTTPS 流

```
ndpi.tls.version              str   TLS 版本 (TLSv1.2, TLSv1.3)
ndpi.tls.ja4                  str   JA4 客户端指纹 (e.g. t13d1517h2_8daaf6152771_b6f405)
ndpi.tls.ja3s                 str   JA3 服务端指纹
ndpi.tls.cipher               str   加密套件
ndpi.tls.unsafe_cipher        int   不安全加密套件标记
ndpi.tls.advertised_alpns     str   广告的 ALPN 列表
ndpi.tls.negotiated_alpn      str   协商后的 ALPN
ndpi.tls.tls_supported_versions str  支持的 TLS 版本列表
ndpi.tls.server_names         str   服务端名称（部分流）
```

#### `ndpi.http` — HTTP 明文流

```
ndpi.http.url                     str   请求 URL
ndpi.http.code                    int   HTTP 状态码
ndpi.http.user_agent              str   User-Agent 字符串
ndpi.http.content_type            str   响应 Content-Type
ndpi.http.request_content_type    str   请求 Content-Type
```

#### `ndpi.dns` — DNS 流

```
ndpi.dns.num_queries    int       查询数
ndpi.dns.num_answers    int       应答数
ndpi.dns.reply_code     int       响应码
ndpi.dns.query_type     int       查询类型
ndpi.dns.rsp_type       int       响应类型
ndpi.dns.rsp_addr       array     响应地址列表
```

#### `ndpi.ssdp` — SSDP 流

```
ndpi.ssdp.METHOD       str        HTTP 方法
ndpi.ssdp.ST           str        搜索目标
ndpi.ssdp.MAN          str        MAN 头
ndpi.ssdp.MX           str        MX 头
ndpi.ssdp.USER_AGENT   str        User-Agent
```

#### `ndpi.bittorrent` — BitTorrent 流

```
ndpi.bittorrent.hash   str        信息哈希
```

#### `ndpi.collectd` — Collectd 流

```
ndpi.collectd.client_username  str  客户端用户名
```

#### `ndpi.dhcp` — DHCP 流

```
ndpi.dhcp.fingerprint     str       指纹
ndpi.dhcp.class_ident     str       类别标识
```

#### `ndpi.kerberos` — Kerberos 流

```
ndpi.kerberos.hostname    str       主机名
ndpi.kerberos.domain      str       域名
ndpi.kerberos.username    str       用户名
```

#### `ndpi.ntp` — NTP 流

```
ndpi.ntp.<0|1>.leap_indicator    int
ndpi.ntp.<0|1>.version           int
ndpi.ntp.<0|1>.mode              int
ndpi.ntp.<0|1>.stratum           int
ndpi.ntp.<0|1>.ppol              int
ndpi.ntp.<0|1>.precision         int
ndpi.ntp.<0|1>.root_delay        float
ndpi.ntp.<0|1>.root_dispersion   float
ndpi.ntp.<0|1>.ref_id            str
ndpi.ntp.<0|1>.ref_time          str
ndpi.ntp.<0|1>.org_time          str
ndpi.ntp.<0|1>.rec_time          str
ndpi.ntp.<0|1>.trans_time        str
```

#### `ndpi.snmp` — SNMP 流

```
ndpi.snmp.version        int       SNMP 版本
ndpi.snmp.primitive      int       操作类型
ndpi.snmp.error_status   int       错误状态
```

#### `ndpi.softether` — SoftEther VPN 流

```
ndpi.softether.client_ip    str    客户端 IP
ndpi.softether.client_port  str    客户端端口
ndpi.softether.hostname     str    主机名
ndpi.softether.fqdn         str    FQDN
```

#### `ndpi.rsh` — RSH 流

```
ndpi.rsh.client_username   str     客户端用户名
ndpi.rsh.server_username   str     服务端用户名
ndpi.rsh.command           str     执行的命令
```

#### `ndpi.telnet` — Telnet 流

```
ndpi.telnet.username     str        用户名
ndpi.telnet.password     str        密码
```

#### `ndpi.tftp` — TFTP 流

```
ndpi.tftp.filename       str        文件名
```

#### `ndpi.natpmp` — NAT-PMP 流

```
ndpi.natpmp.result            int    结果
ndpi.natpmp.internal_port     int    内部端口
ndpi.natpmp.external_port     int    外部端口
ndpi.natpmp.external_address  str    外部地址
```

#### `ndpi.tivoconnect` — TiVo Connect 流

```
ndpi.tivoconnect.identity_uuid  str  设备 UUID
ndpi.tivoconnect.machine        str  机器名
ndpi.tivoconnect.platform       str  平台
ndpi.tivoconnect.services       str  服务列表
```

### ⚠️ AI 协议缺少专属序列化

以下协议在当前 nDPI 5.1.0 中 **没有** 在 `ndpi_dpi2json()` 中注册专属序列化分支，也没有在 `ndpi_flow_struct.protos` 中定义专属字段：

| 协议 | 协议 ID | Dissector | 专属字段 | 序列化 |
|------|--------|-----------|---------|--------|
| MCP | 477 | ✅ mcp.c | ❌ 无 `protos.mcp` | ❌ 无 `case NDPI_PROTOCOL_MCP` |
| Ollama | 478 | ✅ ollama.c | ❌ 无 `protos.ollama` | ❌ 无 |
| NVIDIA Triton | 479 | ✅ nvidia_triton.c | ❌ 无 `protos.triton` | ❌ 无 |
| vLLM | 480 | ✅ vllm.c | ❌ 无 `protos.vllm` | ❌ 无 |
| GitHub Copilot | 470 | ✅ 域名匹配 | ❌ 无 | ❌ 无 |

这意味着 AI 协议的 JSON 输出中只有基础字段（proto/category/confidence/risk 等），没有协议特有的元数据（如 MCP method 名）。

---

## 2. Daemon Events

### 2.1 `init` — nDPId 启动

```
daemon_event_id            int       1
daemon_event_name          str       "init"
alias                      str       实例别名
source                     str       网卡名
thread_id                  int       线程 ID
packet_id                  int       包序号
global_ts_usec             int       全局时间戳 (usec)
version                    str       nDPId 版本
ndpi_version               str       nDPI 版本
ndpi_api_version           int       nDPI API 版本
size_per_flow              int       每流内存大小
max-flows-per-thread       int       每线程最大流数
max-idle-flows-per-thread  int       每线程最大空闲流
reader-thread-count        int       读线程数
flow-scan-interval         int       流扫描间隔
generic-max-idle-time      int       通用空闲超时
icmp-max-idle-time         int       ICMP 空闲超时
udp-max-idle-time          int       UDP 空闲超时
tcp-max-idle-time          int       TCP 空闲超时
max-packets-per-flow-to-send    int  每流最大发送包
max-packets-per-flow-to-process int  每流最大处理包
max-packets-per-flow-to-analyse int  每流最大分析包
uuid                       str       实例 UUID（可选）
```

### 2.2 `status` — 定期统计（默认 600s 间隔）

```
daemon_event_id            int       4
daemon_event_name          str       "status"
alias                      str
source                     str
thread_id                  int
packet_id                  int
packets-captured           int       已捕获包
packets-processed          int       已处理包
pfring_active              bool      PF_RING 是否活动
pfring_recv                int       PF_RING 接收
pfring_drop                int       PF_RING 丢弃
pfring_shunt               int       PF_RING 分流
total-skipped-flows        int       累计跳过流
total-l4-payload-len       int       累计 L4 载荷
total-not-detected-flows   int       累计未检测
total-guessed-flows        int       累计猜测
total-detected-flows       int       累计检测
total-detection-updates    int       累计检测更新
total-updates              int       累计更新
current-active-flows       int       当前活跃流
total-active-flows         int       累计活跃流
total-idle-flows           int       累计空闲流
total-compressions         int       压缩次数
total-compression-diff     int       压缩差异
current-compression-diff   int       当前压缩差异
global-alloc-bytes         int       全局内存分配
global-alloc-count         int       全局分配次数
global-free-bytes          int       全局释放字节
global-free-count          int       全局释放次数
total-events-serialized    int       序列化事件总数
```

### 2.3 `shutdown` — 优雅关闭

```
字段同 status，额外包含关闭原因
```

### 2.4 `reconnect` — UNIX socket 重连

```
字段同 init（精简版）
```

---

## 3. Error Events

```
error_event_id      int       错误类型 (1-17)
error_event_name    str       错误名称
thread_id           int       所在线程
threshold_n         int       当前阈值计数
threshold_n_max     int       最大阈值
```

**17 种错误类型：**

| ID | Name | 说明 |
|----|------|------|
| 1 | Unknown datalink layer packet | 未知数据链路层包 |
| 2 | Unknown L3 protocol | 未知 L3 协议 |
| 3 | Unsupported datalink layer | 不支持的数据链路层 |
| 4 | Packet too short | 包太短 |
| 5 | Unknown packet type | 未知包类型 |
| 6 | Packet header invalid | 包头无效 |
| 7 | IP4 packet too short | IPv4 包太短 |
| 8 | Packet smaller than IP4 header | 包小于 IPv4 头 |
| 9 | nDPI IPv4/L4 payload detection failed | IPv4/L4 检测失败 |
| 10 | IP6 packet too short | IPv6 包太短 |
| 11 | Packet smaller than IP6 header | 包小于 IPv6 头 |
| 12 | nDPI IPv6/L4 payload detection failed | IPv6/L4 检测失败 |
| 13 | TCP packet smaller than expected | TCP 包小于预期 |
| 14 | UDP packet smaller than expected | UDP 包小于预期 |
| 15 | Captured packet size mismatch | 捕获大小不匹配 |
| 16 | Max flows to track reached | 流表满 |
| 17 | Flow memory allocation failed | 流内存分配失败 |

---

## 4. Packet Events（需 `-l` 参数启用）

```
packet_event_id      int       1 或 2
packet_event_name    str       "packet" / "packet-flow"
packet_id            int       包序号
thread_id            int       线程 ID
thread_ts_usec       int       时间戳 (usec)
source               str       网卡名
alias                str       实例别名
pkt                  str       Base64 编码的原始包数据
pkt_len              int       原始包长度
pkt_caplen           int       捕获长度
pkt_datalink         int       数据链路层类型
pkt_type             int       包类型 (0x0800=IPv4, 0x86DD=IPv6)
pkt_l3_offset        int       L3 层偏移字节
pkt_l4_offset        int       L4 层偏移字节
pkt_l4_len           int       L4 层长度
flow_id              int       关联的流 ID（仅 packet-flow）
flow_src_last_pkt_time int     源端最后包时间
flow_dst_last_pkt_time int     目的端最后包时间
flow_idle_time       int       空闲超时
flow_packet_id       int       流内包序号
```

---

## 5. 数据集可用性矩阵

| 数据 | TLS 流 | HTTP 明文 | DNS | 其他 UDP | 说明 |
|------|--------|----------|-----|---------|------|
| proto/category/confidence | ✅ | ✅ | ✅ | ✅ | 总是有 |
| hostname/domainame | ✅ SNI | ✅ Host | ✅ 查询 | ❌ | 部分流有 |
| JA4/JA3 | ✅ | ❌ | ❌ | ❌ | 仅 TLS |
| User-Agent | ❌ 加密 | ✅ | ❌ | ❌ | 仅 HTTP 明文 |
| HTTP URL | ❌ 加密 | ✅ | ❌ | ❌ | 仅 HTTP 明文 |
| DNS query/response | ❌ | ❌ | ✅ | ❌ | 仅 DNS |
| SSDP metadata | ❌ | ❌ | ❌ | ✅ SSDP | 仅 SSDP |
| flow_risk | ✅ | ✅ | ✅ | ✅ | 有风险时 |
| MCP method/session | ❌ | ❌ | ❌ | ❌ | **未序列化** |
| Ollama/vLLM/Triton meta | ❌ | ❌ | ❌ | ❌ | **未序列化** |

---

## 6. 关键局限

1. **TLS 加密流看不到 HTTP 层数据** — 大多数 AI API 调用走 HTTPS，因此 `ndpi.http.user_agent` 不可用，只能依赖 TLS SNI hostname + JA4/JA3 指纹
2. **AI 协议缺少专属序列化** — MCP/Ollama/vLLM/Triton/Copilot 在 nDPI 中只能输出基础协议信息，特有元数据（method 名、session ID、模型名等）不会被写入 JSON
3. **Packet events 包含原始包** — `pkt` 字段是 Base64 编码的完整 L4 载荷，可以用来做深度分析（但 nDPId 默认限制每流仅输出前 15 个包）
4. **`confidence` 是 dict 不是 string** — 格式为 `{"6":"DPI"}`，需用 `.values()` 提取名称
