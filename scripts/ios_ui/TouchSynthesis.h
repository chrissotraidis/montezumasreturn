#import <UIKit/UIKit.h>

// Returns nil on success. This is linked only into the Simulator UI test runner.
NSString * _Nullable MonteHoldTwoTouches(CGPoint first, NSTimeInterval firstDuration,
                                         CGPoint second, NSTimeInterval secondOffset,
                                         NSTimeInterval secondDuration,
                                         UIInterfaceOrientation orientation);
