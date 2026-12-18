# IPARK Panel

Home Assistant에서 [BESTIN](https://github.com/dlxmax/ha-bestin-fork) 기기를 한 화면에 모아 쓰는 비공식 대시보드입니다. HACS 통합 구성요소로 설치하면 카드가 자동 등록됩니다. 별도 계정이나 월패드 비밀번호를 입력하지 않습니다.

## 설치

1. 기기 제어를 위해 기존 BESTIN을 유지하세요. 처음 설치한다면 위 링크에서 스마트홈 2.0 설정 안내를 확인하세요.
2. [HACS에서 IPARK Panel 추가](https://my.home-assistant.io/redirect/hacs_repository/?owner=driftlee9876-sketch&repository=ipark-panel&category=integration)를 누르세요. 직접 추가하려면 HACS → ⋮ → 사용자 지정 저장소에 아래 주소를 넣고 **통합 구성요소**를 선택하세요.

   https://github.com/driftlee9876-sketch/ipark-panel

3. IPARK Panel을 다운로드하고 Home Assistant를 재시작하세요.
4. 설정 → 기기 및 서비스 → 통합 구성요소 추가 → IPARK Panel을 선택하고 제출하세요.
5. 화면을 새로고침하고 대시보드 편집 → 카드 추가 → IPARK Panel을 선택하세요. 선택 사항으로 카드 편집에서 공식 앱을 실행할 Android 기기를 지정하세요.

이전 수동 버전 사용자는 대시보드 리소스에서 기존 /local/ipark-panel.js 등록을 제거하고 브라우저를 새로고침하세요. 기존 카드 설정은 유지할 수 있습니다. 제거 시에는 통합 삭제 후 재시작하세요.

## 기능과 제한

- BESTIN에서 제공하는 조명, 난방, 환기, 에너지, 외출 설정 및 차량 입출차를 표시합니다. 이름으로 분류하므로 단지나 설정에 따라 누락될 수 있습니다. 외출 해제는 월패드에서 하세요.
- 엘리베이터 방향을 누르고 확인하면 실제 호출됩니다. 버튼 이름과 대상을 확인하세요.
- BESTIN 스마트홈 2.0에서 제공한 공동현관 버튼은 문 이름을 확인하고 열기를 승인하면 실제로 작동합니다. 앱 전용 단지에서는 공식 앱으로 연결합니다.
- 방문자, 택배, 커뮤니티, 관리사무소의 공식 앱 버튼은 지정한 기기에서 스마트홈 2.0을 실행합니다. 해당 메뉴는 앱에서 직접 선택합니다.
- Android에 스마트홈 2.0과 Home Assistant Companion이 필요합니다. [앱 실행 권한](https://companion.home-assistant.io/docs/notifications/notification-commands/#launch-app)을 허용하세요. 신뢰하는 사용자만 접근할 수 있는 대시보드에서 사용하세요.
- 날씨는 Home Assistant의 weather 항목을 사용합니다. 관리사무소 번호를 지정하면 전화 앱을 엽니다.
- 모의 데이터로 검사한 버전입니다. 실제 기기 호환성은 환경에 따라 다릅니다.

## 벽 스위치 상태 동기화 · 1.2.0

[ha-bestin-fork](https://github.com/dlxmax/ha-bestin-fork) 1.5.0 소스의 스마트홈 2.0에 맞춘 기능입니다. 설정 → 기기 및 서비스 → IPARK Panel → 설정에서 조명 최소 조회 간격을 고르세요. 기본 30초, 선택값 15·30·60·120초, 0은 추가 조회 중지입니다. 처음 변경하면 이전 조회 주기가 한 번 남을 수 있습니다.

패널이 화면에 없어도 기존 BESTIN 연결을 통해 조명 상태만 읽습니다. 모든 세대 연결을 합쳐 5초마다 한 그룹까지 순서대로 조회합니다. 예를 들어 5개 그룹에서 15초를 선택하면 실제 주기는 최소 25초입니다. 응답 시간과 서버 상태에 따라 더 길어질 수 있습니다. 읽기 실패 시 해당 그룹을 5분간 쉬며 기존 BESTIN의 재시도 제한도 따릅니다. 단지 서버의 제한이나 오류가 보이면 0으로 끄세요.

BESTIN 내부 메서드에 의존하므로 다른 버전에서 동작하지 않을 수 있습니다. 기존 RS-485, 스마트홈 1.0, 구형 앱 연결은 건드리지 않습니다. 중복 세대 연결은 피하세요. 벽에서 조명을 바꾼 뒤 개발자 도구 → 상태에서 해당 light 항목이 갱신되는지 확인하세요. 모의 테스트 실행은 python tests/test_sync.py 입니다.

## 선택 설정

카드 코드 편집기에서 필요한 항목만 추가하세요. 예시 ID는 실제 ID로 교체하세요. 여러 세대가 연결돼 있으면 entry_id로 자동 분류할 통합 항목을 지정하세요. groups에 지정한 항목은 자동 분류보다 우선하며 entry_id와 무관합니다.

~~~yaml
type: custom:ipark-panel
title: 우리 집
weather: weather.home
tablet_notify: notify.mobile_app_example
groups:
  E/V:
    - button.example_elevator_down
  제어:
    - light.example_room
  에너지:
    - sensor.example_energy
  자동차:
    - event.example_car
~~~


## 자동차 위치 표시 · 1.2.1

자동차 탭은 최근 차량 이벤트의 위치를 표시합니다. 정상 위치명은 유지하고, 깨진 문자열을 되돌릴 수 있으면 출차로 표시합니다. 일부 글자가 유실된 특정 패턴은 입차 이벤트와 일치할 때만 입차(추정)로 표시합니다. 원래 기록은 항목을 눌러 확인하세요. 실제 게이트 이름이나 주차 구역은 추측하지 않습니다.

## 현관 앞 복도 움직임 · 1.5.0 로컬 시험판

카드 편집에서 ‘현관 앞 복도 움직임 센서’를 선택하세요. Zigbee2MQTT가 HA에 등록한 motion 또는 occupancy 유형의 binary_sensor를 사용합니다. 기본은 표시 안 함입니다. 센서가 목록에 없으면 해당 유형으로 HA에 등록된 엔티티가 있는지 확인합니다. YAML 편집 시 기존 카드에 `entry_motion: binary_sensor.hallway_occupancy`를 추가하되 실제 엔티티 ID로 바꿉니다.

센서가 보고하는 감지, 미감지, 상태 확인 필요를 표시합니다. 감지 유지 시간은 센서 설정에 따라 달라집니다. 복도 통행도 감지될 수 있습니다. 이 기능은 인증, 카메라, 알림, 잠금장치, ESP32의 전원에 영향을 주지 않습니다. 실제 기기는 연결 전입니다.

## 현관 영상 자동 표시

HA에 등록된 현관 영상이 있어야 합니다. 카드 편집에서 **패널 상단에 자동 표시할 현관 카메라**를 선택하면 패널이 보일 때 실시간 재생을 요청합니다. 기본값은 꺼짐입니다. [설치와 IDC-810 영상 입력 조건](ENTRY-CAMERA.md)을 참조하세요.

## 일반 카메라

[윈도우 웹캠 연결 설명서](windows-camera/README.md)와 함께 사용하세요. Windows에서 내장 또는 USB 카메라를 공유하고 HA의 [MJPEG IP Camera](https://www.home-assistant.io/integrations/mjpeg/)에 등록하면 Agent DVR 없이 볼 수 있습니다. HACS는 패널만 설치합니다. 윈도우 프로그램은 별도입니다.

카메라 탭에서 HA에 직접 등록된 카메라 하나를 골라 재생합니다. 등록된 Agent DVR 통합의 항목은 제외합니다. 카드 편집에서 표시할 카메라를 제한할 수 있습니다. 표시 필터는 접근 권한을 변경하지 않습니다. 자동 표시로 지정한 현관 카메라 외에는 다른 메뉴로 이동하거나 영상을 닫으면 플레이어를 제거합니다. 송출 중지는 카메라를 공유하는 PC에서 진행하세요.
