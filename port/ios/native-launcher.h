#pragma once

#import <UIKit/UIKit.h>

#include "native-menu.h"

@interface MonteLauncherView : UIView
- (instancetype)initWithAction:(void (^)(MonteMenuAction))action;
- (void)presentState:(const MonteLauncherPresentation &)presentation;
@end
